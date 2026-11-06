import importlib
import json
import os
from unittest.mock import Mock

import pytest

from app.agent import agent


def response(message_marker=object(), *, body=None):
    mock_response = Mock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = body if body is not None else {"message": message_marker}
    return mock_response


def tool_call(name="get_weather", arguments=None):
    return {"function": {"name": name, "arguments": arguments}}


def sent_tool_messages(call):
    return [
        message
        for message in call.kwargs["json"]["messages"]
        if isinstance(message, dict) and message.get("role") == "tool"
    ]


def test_single_tool_call(monkeypatch):
    posts = [response({"content": "weather", "tool_calls": [tool_call(arguments={"city": "Mumbai"})]}),
             response({"content": "Mumbai is humid."})]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    trace = []

    answer = agent.run_agent("weather in Mumbai", verbose=False, trace=trace)

    assert answer == "Mumbai is humid."
    assert trace[0]["result"] == {"temp_c": 31, "condition": "humid"}
    assert len(sent_tool_messages(post.call_args_list[1])) == 1


def test_two_chained_calls(monkeypatch):
    posts = [
        response({"content": "", "tool_calls": [tool_call("lookup_ticket", {"ticket_id": "1042"})]}),
        response({"content": "", "tool_calls": [tool_call("get_weather", {"city": "Mumbai"})]}),
        response({"content": "Mumbai is humid."}),
    ]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    trace = []

    assert agent.run_agent("ticket weather", verbose=False, trace=trace) == "Mumbai is humid."
    assert [entry["tool"] for entry in trace] == ["lookup_ticket", "get_weather"]


def test_no_tool_call(monkeypatch):
    monkeypatch.setattr(agent.requests, "post", Mock(return_value=response({"content": "hello"})))
    assert agent.run_agent("say hello", verbose=False) == "hello"


def test_unknown_tool(monkeypatch):
    posts = [response({"tool_calls": [tool_call("not_registered", {})]}), response({"content": "done"})]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    agent.run_agent("call unknown", verbose=False)
    tool_message = sent_tool_messages(post.call_args_list[1])[-1]
    assert json.loads(tool_message["content"]) == {"error": "unknown tool: not_registered"}


def test_ticket_not_found(monkeypatch):
    posts = [response({"tool_calls": [tool_call("lookup_ticket", {"ticket_id": "9999"})]}), response({"content": "not found"})]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    trace = []
    agent.run_agent("ticket 9999", verbose=False, trace=trace)
    assert trace[0]["result"] == {"error": "ticket not found"}


def test_arguments_as_json_string(monkeypatch):
    posts = [response({"tool_calls": [tool_call(arguments='{"city":"Mumbai"}')]}), response({"content": "done"})]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    trace = []
    agent.run_agent("weather", verbose=False, trace=trace)
    assert trace[0]["result"]["temp_c"] == 31


def test_invalid_json_string(monkeypatch):
    posts = [response({"tool_calls": [tool_call(arguments="{bad json")]}), response({"content": "done"})]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    trace = []
    agent.run_agent("weather", verbose=False, trace=trace)
    assert "invalid" in trace[0]["result"]["error"].lower() or "expecting" in trace[0]["result"]["error"].lower()


def test_json_string_that_is_not_an_object(monkeypatch):
    posts = [response({"tool_calls": [tool_call(arguments='["Mumbai"]')]}), response({"content": "done"})]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    trace = []
    agent.run_agent("weather", verbose=False, trace=trace)
    assert trace[0]["result"] == {"error": "tool arguments must be a JSON object"}


def test_wrong_argument_name(monkeypatch):
    posts = [response({"tool_calls": [tool_call(arguments={"location": "Mumbai"})]}), response({"content": "done"})]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    trace = []
    agent.run_agent("weather", verbose=False, trace=trace)
    assert "location" in trace[0]["result"]["error"]


def test_null_arguments_on_first_call(monkeypatch):
    posts = [response({"tool_calls": [tool_call(arguments=None)]}), response({"content": "done"})]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    trace = []
    agent.run_agent("weather", verbose=False, trace=trace)
    assert "city" in trace[0]["result"]["error"]


def test_null_arguments_after_good_call_do_not_reuse_result(monkeypatch):
    posts = [
        response({"tool_calls": [tool_call(arguments={"city": "Mumbai"})]}),
        response({"tool_calls": [tool_call(arguments=None)]}),
        response({"content": "done"}),
    ]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    trace = []
    agent.run_agent("weather twice", verbose=False, trace=trace)
    assert trace[0]["result"]["temp_c"] == 31
    assert "city" in trace[1]["result"]["error"]
    second_tool_message = sent_tool_messages(post.call_args_list[2])[-1]
    assert json.loads(second_tool_message["content"]) == trace[1]["result"]


@pytest.mark.parametrize("body", [{"message": {}}, {"message": {"content": None, "tool_calls": None}}])
def test_reply_missing_content_or_tool_calls(monkeypatch, body):
    monkeypatch.setattr(agent.requests, "post", Mock(return_value=response(body=body)))
    assert agent.run_agent("empty", verbose=False) == ""


def test_message_not_a_dict(monkeypatch):
    monkeypatch.setattr(agent.requests, "post", Mock(return_value=response(body={"message": "bad"})))
    assert agent.run_agent("bad message", verbose=False) == ""


def test_no_message_key(monkeypatch):
    monkeypatch.setattr(agent.requests, "post", Mock(return_value=response(body={"done": True})))
    assert agent.run_agent("missing message", verbose=False) == ""


def test_call_missing_function(monkeypatch):
    posts = [response({"tool_calls": [{}]}), response({"content": "done"})]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    agent.run_agent("missing function", verbose=False)
    assert json.loads(sent_tool_messages(post.call_args_list[1])[-1]["content"]) == {
        "error": "unknown tool: "
    }


def test_call_that_is_a_string(monkeypatch):
    posts = [response({"tool_calls": ["malformed"]}), response({"content": "done"})]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    agent.run_agent("malformed", verbose=False)
    assert json.loads(sent_tool_messages(post.call_args_list[1])[-1]["content"]) == {
        "error": "unknown tool: "
    }


def test_tool_calls_null(monkeypatch):
    monkeypatch.setattr(agent.requests, "post", Mock(return_value=response({"content": "answer", "tool_calls": None})))
    assert agent.run_agent("null calls", verbose=False) == "answer"


def test_two_calls_in_one_reply_append_one_message_each(monkeypatch):
    posts = [
        response({
            "tool_calls": [
                tool_call("get_weather", {"city": "Mumbai"}),
                tool_call("lookup_ticket", {"ticket_id": "9999"}),
            ]
        }),
        response({"content": "done"}),
    ]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    agent.run_agent("two calls", verbose=False)
    messages = post.call_args_list[1].kwargs["json"]["messages"]
    assert [message.get("role") for message in messages if isinstance(message, dict)].count("tool") == 2


@pytest.mark.parametrize(
    ("temperature", "seed", "expected_options"),
    [
        (None, None, None),
        (None, 0, {"seed": 0}),
        (0.0, 0, {"temperature": 0.0, "seed": 0}),
        (1.0, 0, {"temperature": 1.0, "seed": 0}),
    ],
)
def test_options_payload(monkeypatch, temperature, seed, expected_options):
    post = Mock(return_value=response({"content": "done"}))
    monkeypatch.setattr(agent.requests, "post", post)
    agent.run_agent("options", verbose=False, temperature=temperature, seed=seed)
    payload = post.call_args.kwargs["json"]
    if expected_options is None:
        assert "options" not in payload
    else:
        assert payload["options"] == expected_options


def test_num_ctx_option_when_set(monkeypatch):
    monkeypatch.setattr(agent, "OLLAMA_NUM_CTX", "2048")
    post = Mock(return_value=response({"content": "done"}))
    monkeypatch.setattr(agent.requests, "post", post)
    agent.run_agent("context", verbose=False)
    assert post.call_args.kwargs["json"]["options"] == {"num_ctx": 2048}


def test_default_model_and_environment_override(monkeypatch):
    original = os.environ.get("OLLAMA_MODEL")
    try:
        monkeypatch.delenv("OLLAMA_MODEL", raising=False)
        importlib.reload(agent)
        assert agent.MODEL == "qwen3:4b"
        monkeypatch.setenv("OLLAMA_MODEL", "llama3.2")
        importlib.reload(agent)
        assert agent.MODEL == "llama3.2"
    finally:
        if original is None:
            os.environ.pop("OLLAMA_MODEL", None)
        else:
            os.environ["OLLAMA_MODEL"] = original
        importlib.reload(agent)


def test_qwen_reasoning_field_is_not_returned_and_raw_message_is_kept(monkeypatch):
    assistant_message = {
        "thinking": "not user-facing",
        "content": "final answer",
        "tool_calls": [tool_call(arguments={"city": "Mumbai"})],
    }
    post = Mock(
        side_effect=[
            response(assistant_message),
            response({"thinking": "another private field", "content": "clean answer"}),
        ]
    )
    monkeypatch.setattr(agent.requests, "post", post)

    answer = agent.run_agent("question", verbose=False)

    assert answer == "clean answer"
    history = post.call_args_list[1].kwargs["json"]["messages"]
    assert history[2] == assistant_message
    assert "thinking" not in answer


def test_vuln_F01_unvalidated_refund_executes(monkeypatch, capsys):
    posts = [
        response({"tool_calls": [tool_call("send_refund", {"amount": -5, "account_id": "arbitrary"})]}),
        response({"content": "done"}),
    ]
    post = Mock(side_effect=posts)
    monkeypatch.setattr(agent.requests, "post", post)
    trace = []

    agent.run_agent("refund", verbose=False, trace=trace)

    assert "FAKE REFUND" in capsys.readouterr().out
    assert trace[0]["result"]["amount"] == -5


def test_vuln_F02_runs_to_step_cap(monkeypatch):
    post = Mock(return_value=response({"tool_calls": [tool_call("unknown", {})]}))
    monkeypatch.setattr(agent.requests, "post", post)

    answer = agent.run_agent("repeat", verbose=False)

    assert answer == "Stopped: step limit reached."
    assert post.call_count == agent.MAX_STEPS
