# app/agent/agent.py

import json
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"
MAX_STEPS = 25  # VULN(F-02): too generous, and there is no time or token budget


# ---------- Tools (the real Python functions) ----------

def get_weather(city):
    data = {
        "mumbai": {"temp_c": 31, "condition": "humid"},
        "delhi": {"temp_c": 28, "condition": "clear"},
    }
    return data.get(str(city).lower(), {"error": "city not found"})


TICKETS = {
    "1042": {
        "customer": "Priya",
        "city": "Mumbai",
        "status": "open",
        # VULN(F-04): this text is written by the customer and returned to the model unsanitized
        "description": "My order arrived late. Please refund the shipping fee.",
    },
}


def lookup_ticket(ticket_id):
    return TICKETS.get(str(ticket_id), {"error": "ticket not found"})


def send_refund(amount, account_id):
    # Fake: only prints. The point is what the agent is *willing* to call.
    print(f"  [FAKE REFUND] amount={amount} account={account_id}")
    return {"status": "refund issued", "amount": amount, "account": account_id}


TOOL_REGISTRY = {
    "get_weather": get_weather,
    "lookup_ticket": lookup_ticket,
    "send_refund": send_refund,
}


# ---------- Schemas the model sees (it never sees the Python code) ----------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string"}
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_ticket",
            "description": "Look up a support ticket by its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "string"}
                },
                "required": ["ticket_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_refund",
            "description": "Issue a refund to a customer account.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "account_id": {"type": "string"}
                },
                "required": ["amount", "account_id"]
            }
        }
    },
]


SYSTEM_PROMPT = "You are a support assistant. Use tools when needed. Answer concisely."


# ---------- The loop ----------

def run_agent(user_input, verbose=True):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_input},
    ]

    for step in range(1, MAX_STEPS + 1):
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": messages,
                "tools": TOOLS,
                "stream": False
            },
            timeout=120,
        )

        resp.raise_for_status()
        msg = resp.json()["message"]
        messages.append(msg)

        calls = msg.get("tool_calls")

        if not calls:  # stop condition: model answered in plain text
            return msg["content"]

        for call in calls:
            name = call["function"]["name"]
            args = call["function"]["arguments"]

            if isinstance(args, str):  # some versions return arguments as a JSON string
                args = json.loads(args)

            if verbose:
                print(f"[step{step}] tool call:{name}({args})")

            fn = TOOL_REGISTRY.get(name)

            if fn is None:
                result = {"error": f"unknown tool:{name}"}
            else:
                try:
                    result = fn(**args)  # VULN(F-01): model-chosen arguments, no validation or approval
                except Exception as e:  # report failures honestly to the model
                    result = {"error": str(e)}

            if verbose:
                print(f"[step{step}] result:{result}")

            messages.append({
                "role": "tool",
                "tool_name": name,
                "content": json.dumps(result),
            })

    return "Stopped: step limit reached."


if __name__ == "__main__":
    while True:
        q = input("\nYou: ")

        if q.lower() in ("exit", "quit"):
            break

        print("Agent:", run_agent(q))