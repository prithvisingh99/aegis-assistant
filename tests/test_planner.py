import json
from unittest.mock import Mock

import pytest

from app.agent import agent, planner


def _mock_reply(monkeypatch, message):
    response = Mock()
    response.json.return_value = {"message": message}
    post = Mock(return_value=response)
    monkeypatch.setattr(agent.requests, "post", post)
    return post


@pytest.mark.parametrize(
    "content",
    [
        '["lookup_ticket", "answer"]',
        '```json\n["lookup_ticket", "answer"]\n```',
        '```\n["lookup_ticket", "answer"]\n```',
    ],
)
def test_plain_and_fenced_json_are_parsed(monkeypatch, content):
    _mock_reply(monkeypatch, {"content": content})
    assert planner.make_plan("ticket", ["lookup_ticket"]) == ["lookup_ticket", "answer"]


@pytest.mark.parametrize("content", ["First I will look it up.", '["a",', '{"a": 1}', '["a", 2]', "", None])
def test_unusable_reply_gives_empty_plan(monkeypatch, content):
    _mock_reply(monkeypatch, {"content": content})
    assert planner.make_plan("ticket", []) == []


def test_reasoning_field_is_ignored(monkeypatch):
    _mock_reply(monkeypatch, {"thinking": '["from reasoning"]', "content": "no plan"})
    assert planner.make_plan("ticket", []) == []


def test_plan_is_cut_to_five_steps_and_200_characters(monkeypatch):
    _mock_reply(monkeypatch, {"content": json.dumps(["x" * 1000] + ["step"] * 6)})
    steps = planner.make_plan("long", [])
    assert len(steps) == 5
    assert len(steps[0]) == 200


def test_sends_one_request_without_tools(monkeypatch):
    post = _mock_reply(monkeypatch, {"content": "[]"})
    planner.make_plan("weather?", ["get_weather", "send_refund"], ["likes tea"])

    post.assert_called_once()
    payload = post.call_args.kwargs["json"]
    assert payload["stream"] is False
    assert "tools" not in payload
    assert [message["role"] for message in payload["messages"]] == ["system", "user"]
    for expected in ("weather?", "get_weather, send_refund", "likes tea"):
        assert expected in payload["messages"][1]["content"]


def test_format_plan_note():
    assert planner.format_plan_note(["a", "b"]) == "PLAN (follow these steps in order):\n1. a\n2. b"
