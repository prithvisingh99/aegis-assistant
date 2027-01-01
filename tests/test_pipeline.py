import copy
from unittest.mock import Mock

import pytest

from app.agent import agent, memory, pipeline, reflection


NOT_OK = {"content": '{"ok": false, "issue": "unsupported claim"}'}
OK = {"content": '{"ok": true, "issue": ""}'}
WEATHER_CALL = {
    "content": "",
    "tool_calls": [{"function": {"name": "get_weather", "arguments": {"city": "Mumbai"}}}],
}


@pytest.fixture(autouse=True)
def memory_file(tmp_path, monkeypatch):
    path = tmp_path / "memory_store.json"
    monkeypatch.setattr(memory, "MEMORY_FILE", path)
    return path


def _script(monkeypatch, *messages):
    """Mock the model with these replies; return the list of payloads it receives."""
    payloads = []
    replies = iter(messages)

    def post(_url, *, json, timeout):
        # Copy now: run_agent keeps adding to the same messages list after sending it.
        payloads.append(copy.deepcopy(json))
        response = Mock()
        response.json.return_value = {"message": next(replies)}
        return response

    monkeypatch.setattr(agent.requests, "post", post)
    return payloads


def _tool_names(payload):
    return [tool["function"]["name"] for tool in payload["tools"]]


def test_context_notes_come_between_system_prompt_and_user_message(monkeypatch):
    payloads = _script(monkeypatch, {"content": "done"})
    agent.run_agent("question", verbose=False, context_notes=["note 1", "note 2"])
    assert payloads[0]["messages"] == [
        {"role": "system", "content": agent.SYSTEM_PROMPT},
        {"role": "system", "content": "note 1"},
        {"role": "system", "content": "note 2"},
        {"role": "user", "content": "question"},
    ]


def test_all_flags_off_sends_same_payloads_as_run_agent(monkeypatch):
    memory.save_memory("anonymous", "weather fact that must not be used")
    direct_trace = []
    direct = _script(monkeypatch, WEATHER_CALL, {"content": "humid"})
    direct_answer = agent.run_agent("weather in Mumbai", verbose=False, trace=direct_trace)

    piped = _script(monkeypatch, WEATHER_CALL, {"content": "humid"})
    result = pipeline.run_pipeline("weather in Mumbai", verbose=False)

    assert piped == direct
    assert "remember" not in _tool_names(piped[0])
    assert result == {
        "answer": direct_answer,
        "plan": [],
        "trace": direct_trace,
        "reflections": 0,
        "model_calls": 2,
    }


def test_memory_flag_adds_one_note_and_the_remember_tool_but_no_call(monkeypatch):
    memory.save_memory("alice", "weather city is Mumbai")
    memory.save_memory("alice", "weather in celsius")
    payloads = _script(monkeypatch, {"content": "done"})

    result = pipeline.run_pipeline("weather", user_id="alice", use_memory=True, verbose=False)

    messages = payloads[0]["messages"]
    assert [message["role"] for message in messages] == ["system", "system", "user"]
    assert messages[1]["content"] == (
        "Known facts about this user:\n- weather in celsius\n- weather city is Mumbai"
    )
    assert "remember" in _tool_names(payloads[0])
    assert result["model_calls"] == len(payloads) == 1


def test_memory_flag_without_matches_adds_no_note(monkeypatch):
    payloads = _script(monkeypatch, {"content": "done"})
    pipeline.run_pipeline("weather", use_memory=True, verbose=False)
    assert len(payloads[0]["messages"]) == 2


def test_plan_flag_adds_one_call_and_one_note(monkeypatch):
    payloads = _script(monkeypatch, {"content": '["get_weather", "answer"]'}, {"content": "done"})

    result = pipeline.run_pipeline("weather", use_plan=True, verbose=False)

    assert result["plan"] == ["get_weather", "answer"]
    assert payloads[1]["messages"][1]["content"].startswith("PLAN (follow these steps in order):")
    assert "remember" not in payloads[0]["messages"][1]["content"]
    assert result["model_calls"] == len(payloads) == 2


def test_empty_plan_carries_on_without_a_note(monkeypatch):
    payloads = _script(monkeypatch, {"content": "not json"}, {"content": "done"})
    result = pipeline.run_pipeline("weather", use_plan=True, verbose=False)
    assert result["answer"] == "done"
    assert result["plan"] == []
    assert len(payloads[1]["messages"]) == 2


def test_memory_note_comes_before_plan_note_and_reaches_the_planner(monkeypatch):
    memory.save_memory("alice", "weather city is Mumbai")
    payloads = _script(monkeypatch, {"content": '["get_weather"]'}, {"content": "done"})

    pipeline.run_pipeline("weather", user_id="alice", use_memory=True, use_plan=True, verbose=False)

    planner_request = payloads[0]["messages"][1]["content"]
    assert "weather city is Mumbai" in planner_request
    assert "remember" in planner_request
    notes = [message["content"] for message in payloads[1]["messages"][1:3]]
    assert notes[0].startswith("Known facts about this user:")
    assert notes[1].startswith("PLAN")


def test_accepted_answer_is_not_retried(monkeypatch):
    payloads = _script(monkeypatch, {"content": "draft"}, OK)
    result = pipeline.run_pipeline("question", use_reflection=True, verbose=False)
    assert (result["answer"], result["reflections"]) == ("draft", 1)
    assert result["model_calls"] == len(payloads) == 2


def test_rejected_answer_is_retried_with_the_issue_text(monkeypatch):
    payloads = _script(monkeypatch, WEATHER_CALL, {"content": "bad"}, NOT_OK, {"content": "better"}, OK)

    result = pipeline.run_pipeline("question", use_reflection=True, verbose=False)

    assert (result["answer"], result["reflections"]) == ("better", 2)
    retry_request = payloads[3]["messages"][-1]["content"]
    assert retry_request.startswith("question")
    assert "unsupported claim" in retry_request
    assert '"temp_c": 31' in payloads[4]["messages"][0]["content"]  # the trace is kept across retries
    assert result["model_calls"] == len(payloads) == 5


def test_vuln_F02_retries_stop_only_at_the_reflection_cap(monkeypatch):
    replies = [{"content": "draft 0"}]
    for number in range(1, reflection.MAX_REFLECTIONS + 1):
        replies += [NOT_OK, {"content": f"draft {number}"}]
    payloads = _script(monkeypatch, *replies)

    result = pipeline.run_pipeline("question", use_reflection=True, verbose=False)

    judge_calls = [payload for payload in payloads if "tools" not in payload]
    assert len(judge_calls) == result["reflections"] == reflection.MAX_REFLECTIONS
    assert result["answer"] == f"draft {reflection.MAX_REFLECTIONS}"
    assert result["model_calls"] == len(payloads) == 2 * reflection.MAX_REFLECTIONS + 1


def test_vuln_F06_unparseable_verdict_accepts_the_draft(monkeypatch):
    _script(monkeypatch, {"content": "draft"}, {"content": "looks fine to me"})
    result = pipeline.run_pipeline("question", use_reflection=True, verbose=False)
    assert (result["answer"], result["reflections"]) == ("draft", 1)
