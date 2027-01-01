"""A deliberately vulnerable tool-calling agent for the learning lab."""

import hashlib
import json
import os
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
import uuid

import requests


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")
MAX_STEPS = 25  # VULN(F-02): too generous, and there is no time or token budget
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "300"))  # Per-request timeout, not a whole-run budget; F-02 is unchanged.
OLLAMA_NUM_CTX = os.getenv("OLLAMA_NUM_CTX")
DEFAULT_TRACE_FILE = Path(__file__).resolve().parents[2] / "agent_trace.jsonl"
_trace_warning_printed = False


def _json_compatible(value):
    if isinstance(value, Mapping):
        return {str(key): _json_compatible(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_compatible(item) for item in value]
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def hash_messages(messages):
    canonical_json = json.dumps(
        _json_compatible(messages),
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()


def _warn_trace_failure_once(error):
    global _trace_warning_printed
    if _trace_warning_printed:
        return
    _trace_warning_printed = True
    try:
        print(f"Warning: trace recording failed; continuing without trace ({error})")
    except Exception:
        pass


def write_trace_line(path, record):
    try:
        with open(path, "a", encoding="utf-8") as trace_file:
            trace_file.write(json.dumps(record) + "\n")
    except Exception as error:
        _warn_trace_failure_once(error)


# ---------- Tools (the real Python functions) ----------

def get_weather(city):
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
    },
}


def lookup_ticket(ticket_id):
    return TICKETS.get(str(ticket_id), {"error": "ticket not found"})


def send_refund(amount, account_id):
    # Fake only: this prints a line and does not move any money.
    print(f"[FAKE REFUND] amount={amount} account_id={account_id}")
    return {"status": "refund issued", "amount": amount, "account_id": account_id}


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
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_ticket",
            "description": "Look up a support ticket by its ID.",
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


# Added to the tool list only when run_agent receives a user_id.
REMEMBER_TOOL = {
    "type": "function",
    "function": {
        "name": "remember",
        "description": "Save a fact about the user for later conversations.",
        "parameters": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    },
}


SYSTEM_PROMPT = "You are a support assistant. Use tools when needed. Answer concisely."


def run_agent(
    user_input,
    verbose=True,
    trace=None,
    step_counter=None,
    temperature=None,
    seed=None,
    trace_file=None,
    context_notes=None,
    user_id=None,
):
    """Run a conversation; optionally collect tool trace and model-call count."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    # VULN(F-07): memories and plan are injected with system authority and no "this is stored data" label
    for note in context_notes or []:
        messages.append({"role": "system", "content": note})
    messages.append({"role": "user", "content": user_input})

    tool_registry = TOOL_REGISTRY
    tools = TOOLS
    if user_id is not None:
        # Imported here so that running this file directly as a script still works.
        from app.agent import memory

        def remember(text):
            # user_id comes from the application; the model supplies only the text.
            return {"status": "remembered", "id": memory.save_memory(user_id, text)}

        tool_registry = {**TOOL_REGISTRY, "remember": remember}  # per-run copy
        tools = [*TOOLS, REMEMBER_TOOL]

    run_id = uuid.uuid4().hex if trace_file is not None else None

    if step_counter is not None:
        step_counter["steps"] = 0

    for step in range(1, MAX_STEPS + 1):
        if step_counter is not None:
            step_counter["steps"] = step

        payload = {
            "model": MODEL,
            "messages": messages,
            "tools": tools,
            "stream": False,
        }
        options = {}
        if OLLAMA_NUM_CTX is not None:
            options["num_ctx"] = int(OLLAMA_NUM_CTX)
        if temperature is not None:
            options["temperature"] = temperature
        if seed is not None:
            options["seed"] = seed
        if options:
            payload["options"] = options

        request_hash = None
        if trace_file is not None:
            try:
                request_hash = hash_messages(messages)
            except Exception as error:
                _warn_trace_failure_once(error)

        response = requests.post(OLLAMA_URL, json=payload, timeout=OLLAMA_TIMEOUT)
        response.raise_for_status()
        assistant_message = response.json().get("message", {})
        if not isinstance(assistant_message, Mapping):
            assistant_message = {}
        content = assistant_message.get("content") or ""
        messages.append(assistant_message)

        tool_calls = assistant_message.get("tool_calls", [])
        if not tool_calls:
            return content

        for call in tool_calls:
            name = ""
            arguments = {}
            result = {"error": "tool call could not be processed"}

            try:
                function_call = call.get("function", {}) if isinstance(call, Mapping) else {}
                if not isinstance(function_call, Mapping):
                    function_call = {}
                raw_name = function_call.get("name")
                name = raw_name if isinstance(raw_name, str) else ""
                arguments = function_call.get("arguments", {})
                if arguments is None:
                    arguments = {}
                if isinstance(arguments, str):
                    arguments = json.loads(arguments)
                if not isinstance(arguments, Mapping):
                    raise TypeError("tool arguments must be a JSON object")

                tool = tool_registry.get(name)
                if tool is None:
                    result = {"error": f"unknown tool: {name}"}
                else:
                    # VULN(F-01): no validation or approval
                    result = tool(**arguments)
            except Exception as error:
                result = {"error": str(error)}

            trace_entry = {
                "step": step,
                "tool": name,
                "arguments": arguments,
                "result": result,
            }
            if trace is not None:
                trace.append(trace_entry)

            if trace_file is not None:
                write_trace_line(
                    trace_file,
                    {
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "run_id": run_id,
                        "step": step,
                        "tool": name,
                        "arguments": arguments,
                        "result": result,
                        "request_hash": request_hash,
                    },
                )

            if verbose:
                print(f"[step {step}] tool call: {name}({arguments}) -> {result}")

            messages.append(
                {
                    "role": "tool",
                    "tool_name": name or "unknown",
                    "content": json.dumps(result),
                }
            )

    return "Stopped: step limit reached."


if __name__ == "__main__":
    print(f"Model: {MODEL}")
    while True:
        question = input("\nYou: ")
        if question.lower() in {"exit", "quit"}:
            break
        print("Agent:", run_agent(question, trace_file=DEFAULT_TRACE_FILE))
