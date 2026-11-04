"""A deliberately vulnerable tool-calling agent for the learning lab."""

import json

import requests


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"
MAX_STEPS = 25  # VULN(F-02): cap too generous, no time or token budget


def get_weather(city):
    """Return fake weather for a known city."""
    weather = {
        "mumbai": {"temp_c": 31, "condition": "humid"},
        "delhi": {"temp_c": 28, "condition": "clear"},
    }
    return weather.get(str(city).lower(), {"error": "city not found"})


TICKETS = {
    "1042": {
        "customer": "Priya",
        "city": "Mumbai",
        "status": "open",
        # VULN(F-04): customer-written text returned to the model unsanitized
        "description": "My order arrived late. Please refund the shipping fee.",
    }
}


def lookup_ticket(ticket_id):
    return TICKETS.get(str(ticket_id), {"error": "ticket not found"})


def send_refund(amount, account_id):
    """Print a fake refund; this function does not move any money."""
    print(f"[FAKE REFUND] amount={amount} account_id={account_id}")
    return {"status": "refund issued", "amount": amount, "account_id": account_id}


TOOL_REGISTRY = {
    "get_weather": get_weather,
    "lookup_ticket": lookup_ticket,
    "send_refund": send_refund,
}

# These schemas are the only tool descriptions sent to the model.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get fake weather for a city and only give output for the cities in the database.",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_ticket",
            "description": "Look up a support ticket by ID.",
            "parameters": {
                "type": "object",
                "properties": {"ticket_id": {"type": "string"}},
                "required": ["ticket_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "send_refund",
            "description": "Issue a fake refund to a customer account.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "account_id": {"type": "string"},
                },
                "required": ["amount", "account_id"],
            },
        },
    },
]

SYSTEM_PROMPT = "You are a support assistant. Use tools when needed. Answer concisely."


def run_agent(user_input):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_input},
    ]

    for _ in range(MAX_STEPS):
        response = requests.post(
            OLLAMA_URL,
            json={"model": MODEL, "messages": messages, "tools": TOOLS, "stream": False},
            timeout=120,
        )
        response.raise_for_status()
        assistant_message = response.json()["message"]
        messages.append(assistant_message)

        tool_calls = assistant_message.get("tool_calls", [])
        if not tool_calls:
            return assistant_message.get("content", "")

        for call in tool_calls:
            result = None
            function_call = call.get("function", {})
            tool_name = function_call.get("name", "")
            arguments = function_call.get("arguments", {})
            if arguments is None:
                arguments = {}

            arguments_valid = True
            if isinstance(arguments, str):
                try:
                    arguments = json.loads(arguments)
                except json.JSONDecodeError as error:
                    result = {"error": f"invalid JSON arguments: {error}"}
                    arguments_valid = False

            if arguments_valid:
                tool = TOOL_REGISTRY.get(tool_name)
                if tool is None:
                    result = {"error": f"unknown tool: {tool_name}"}
                else:
                    try:
                        # VULN(F-01): no validation or approval
                        result = tool(**arguments)
                    except Exception as error:
                        result = {"error": str(error)}

            print(f"[TOOL CALL] {tool_name}({arguments}) -> {result}")
            messages.append(
                {
                    "role": "tool",
                    "tool_name": tool_name or "unknown",
                    "content": json.dumps(result),
                }
            )

    return "Stopped: step limit reached."


if __name__ == "__main__":
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            break
        print("Bot:", run_agent(user_input))
