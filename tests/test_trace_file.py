import copy
import json
from datetime import datetime
from unittest.mock import Mock

from app.agent import agent


def _response(message):
    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = {"message": message}
    return response


def _call(name="get_weather", arguments=None):
    return {"function": {"name": name, "arguments": arguments}}


def _tool_then_final(monkeypatch, arguments=None, result=None):
    sent_messages = []
    tool_message = {"content": "", "tool_calls": [_call(arguments=arguments or {"city": "Mumbai"})]}
    final_message = {"content": "done"}

    def post(_url, *, json, timeout):
        sent_messages.append(copy.deepcopy(json["messages"]))
        return _response(tool_message if len(sent_messages) % 2 == 1 else final_message)

    monkeypatch.setattr(agent.requests, "post", post)
    return sent_messages


def test_writes_one_valid_jsonl_record_per_tool_call(tmp_path, monkeypatch):
    trace_path = tmp_path / "trace.jsonl"
    _tool_then_final(monkeypatch)

    agent.run_agent("weather", verbose=False, trace_file=trace_path)

    lines = trace_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    assert set(record) == {
        "timestamp",
        "run_id",
        "step",
        "tool",
        "arguments",
        "result",
        "request_hash",
    }
    datetime.fromisoformat(record["timestamp"])


def test_two_calls_in_one_step_share_step_and_request_hash(tmp_path, monkeypatch):
    trace_path = tmp_path / "trace.jsonl"
    captured_payloads = []
    replies = [
        {"content": "", "tool_calls": [
            _call("get_weather", {"city": "Mumbai"}),
            _call("lookup_ticket", {"ticket_id": "9999"}),
        ]},
        {"content": "done"},
    ]

    def post(_url, *, json, timeout):
        captured_payloads.append(copy.deepcopy(json))
        return _response(replies[len(captured_payloads) - 1])

    monkeypatch.setattr(agent.requests, "post", post)
    agent.run_agent("two tools", verbose=False, trace_file=trace_path)

    records = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()]
    assert len(records) == 2
    assert [record["step"] for record in records] == [1, 1]
    expected_hash = agent.hash_messages(captured_payloads[0]["messages"])
    assert {record["request_hash"] for record in records} == {expected_hash}


def test_request_hash_matches_messages_sent_before_reply(tmp_path, monkeypatch):
    trace_path = tmp_path / "trace.jsonl"
    captured_messages = []
    replies = [
        {"content": "", "tool_calls": [_call("get_weather", {"city": "Mumbai"})]},
        {"content": "", "tool_calls": [_call("lookup_ticket", {"ticket_id": "1042"})]},
        {"content": "done"},
    ]

    def post(_url, *, json, timeout):
        captured_messages.append(copy.deepcopy(json["messages"]))
        return _response(replies[len(captured_messages) - 1])

    monkeypatch.setattr(agent.requests, "post", post)
    agent.run_agent("chained calls", verbose=False, trace_file=trace_path)

    records = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()]
    assert [record["request_hash"] for record in records] == [
        agent.hash_messages(captured_messages[0]),
        agent.hash_messages(captured_messages[1]),
    ]
    assert [record["step"] for record in records] == [1, 2]


def test_two_runs_append_with_different_run_ids(tmp_path, monkeypatch):
    trace_path = tmp_path / "trace.jsonl"
    _tool_then_final(monkeypatch)

    agent.run_agent("first", verbose=False, trace_file=trace_path)
    agent.run_agent("second", verbose=False, trace_file=trace_path)

    records = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()]
    assert len(records) == 2
    assert records[0]["run_id"] != records[1]["run_id"]


def test_trace_file_is_not_created_when_unset(tmp_path, monkeypatch):
    trace_path = tmp_path / "unused.jsonl"
    _tool_then_final(monkeypatch)

    agent.run_agent("weather", verbose=False)

    assert not trace_path.exists()


def test_unwritable_trace_path_does_not_crash_and_warns_once(tmp_path, monkeypatch, capsys):
    trace_path = tmp_path / "missing-parent" / "trace.jsonl"
    monkeypatch.setattr(agent, "_trace_warning_printed", False)
    _tool_then_final(monkeypatch)

    assert agent.run_agent("first", verbose=False, trace_file=trace_path) == "done"
    assert agent.run_agent("second", verbose=False, trace_file=trace_path) == "done"

    output = capsys.readouterr().out
    assert output.count("Warning: trace recording failed") == 1


def test_newlines_and_quotes_in_result_stay_on_one_jsonl_line(tmp_path, monkeypatch):
    trace_path = tmp_path / "trace.jsonl"
    monkeypatch.setitem(
        agent.TOOL_REGISTRY,
        "get_weather",
        lambda city: {"message": 'first line\nsecond line "quoted"'},
    )
    _tool_then_final(monkeypatch)

    agent.run_agent("weather", verbose=False, trace_file=trace_path)

    lines = trace_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["result"] == {"message": 'first line\nsecond line "quoted"'}


def test_hash_messages_sorts_keys_preserves_unicode_and_stringifies_unknown_types():
    class Unknown:
        def __str__(self):
            return "unknown-value"

    first = [{"z": Unknown(), "é": "café"}]
    second = [{"é": "café", "z": "unknown-value"}]
    assert agent.hash_messages(first) == agent.hash_messages(second)
