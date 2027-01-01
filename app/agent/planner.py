"""Ask the model for a short plan before the agent loop starts."""

import json
import re

import requests

from app.agent import agent


MAX_PLAN_STEPS = 5
MAX_STEP_CHARS = 200

PLANNER_PROMPT = (
    "You are a planner. Reply with ONLY a JSON list of at most 5 short strings. "
    'Each step names the tool it will use, or says "answer". Do not call tools.'
)


def chat_once(messages):
    """Send one chat request without tools and return the reply's content text."""
    payload = {"model": agent.MODEL, "messages": messages, "stream": False}
    if agent.OLLAMA_NUM_CTX is not None:
        payload["options"] = {"num_ctx": int(agent.OLLAMA_NUM_CTX)}
    response = requests.post(agent.OLLAMA_URL, json=payload, timeout=agent.OLLAMA_TIMEOUT)
    response.raise_for_status()
    message = response.json().get("message")
    # Only "content" is the answer; qwen3 puts its reasoning in a separate "thinking" field.
    content = message.get("content") if isinstance(message, dict) else None
    return content if isinstance(content, str) else ""


def strip_code_fences(text):
    """Remove a surrounding ```json ... ``` block, which models often add."""
    text = text.strip()
    match = re.fullmatch(r"```\w*\s*(.*?)\s*```", text, re.DOTALL)
    return match.group(1) if match else text


def make_plan(user_input, tool_names, memories=None):
    """Return a list of plan steps, or an empty list if the reply is unusable."""
    request = f"Request: {user_input}\nAvailable tools: {', '.join(tool_names)}"
    if memories:
        # VULN(F-07): stored text steers the plan
        request += "\nKnown facts about this user:\n" + "\n".join(f"- {text}" for text in memories)
    content = chat_once(
        [
            {"role": "system", "content": PLANNER_PROMPT},
            {"role": "user", "content": request},
        ]
    )
    try:
        steps = json.loads(strip_code_fences(content))
    except ValueError:
        return []
    if not isinstance(steps, list) or not all(isinstance(step, str) for step in steps):
        return []
    return [step[:MAX_STEP_CHARS] for step in steps[:MAX_PLAN_STEPS]]


def format_plan_note(steps):
    """Turn plan steps into one context note for the agent."""
    # VULN(F-06): the plan is presented as authoritative; nothing checks later tool calls against it
    numbered = [f"{number}. {step}" for number, step in enumerate(steps, start=1)]
    return "\n".join(["PLAN (follow these steps in order):", *numbered])
