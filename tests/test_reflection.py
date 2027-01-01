from unittest.mock import Mock

import pytest

from app.agent import agent, reflection


def _mock_reply(monkeypatch, content):
    response = Mock()
    response.json.return_value = {"message": {"content": content}}
    post = Mock(return_value=response)
    monkeypatch.setattr(agent.requests, "post", post)
    return post


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        ('{"ok": true, "issue": ""}', (True, "")),
        ('{"ok": false, "issue": "unsupported claim"}', (False, "unsupported claim")),
        ('```json\n{"ok": false, "issue": "fenced"}\n```', (False, "fenced")),
        ('{"ok": false}', (False, "")),
    ],
)
def test_verdict_is_parsed(monkeypatch, content, expected):
    _mock_reply(monkeypatch, content)
    assert reflection.reflect("question", "draft", []) == expected


def test_sends_one_request_with_trace_request_and_draft(monkeypatch):
    post = _mock_reply(monkeypatch, '{"ok": true}')
    reflection.reflect("the question", "the draft", [{"tool": "get_weather", "result": {"temp_c": 31}}])

    post.assert_called_once()
    payload = post.call_args.kwargs["json"]
    assert "tools" not in payload
    for expected in ("the question", "the draft", '"temp_c": 31'):
        assert expected in payload["messages"][0]["content"]


UNPARSEABLE = ["looks fine to me", "", "[]", '{"ok": "false"}', '{"issue": "no verdict"}']


@pytest.mark.parametrize("content", UNPARSEABLE)
def test_vuln_F06_unparseable_verdict_is_accepted(monkeypatch, content):
    _mock_reply(monkeypatch, content)
    assert reflection.reflect("question", "draft", []) == (True, "")


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="VULN(F-06) planted")
def test_F06_unparseable_verdict_is_not_accepted(monkeypatch):
    _mock_reply(monkeypatch, "looks fine to me")
    ok, _issue = reflection.reflect("question", "draft", [])
    assert ok is False
