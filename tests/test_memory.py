import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from app.agent import agent, memory


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def memory_file(tmp_path, monkeypatch):
    """Keep every test away from the real memory file and from Ollama."""
    path = tmp_path / "memory_store.json"
    monkeypatch.setattr(memory, "MEMORY_FILE", path)
    monkeypatch.setattr(agent.requests, "post", Mock(side_effect=AssertionError("unexpected model call")))
    return path


def _reply(message):
    response = Mock()
    response.json.return_value = {"message": message}
    return response


def test_default_path_is_repo_root():
    # Read from a new process because the fixture replaces the path in this one.
    code = "from app.agent import memory; print(memory.MEMORY_FILE)"
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=PROJECT_ROOT, capture_output=True, text=True, check=True
    )
    assert Path(result.stdout.strip()) == PROJECT_ROOT / "memory_store.json"


def test_save_then_recall_round_trip():
    memory_id = memory.save_memory("alice", "Prefers email contact")
    entry = memory.recall_memories("alice", "EMAIL please")[0]
    assert entry["id"] == memory_id
    assert entry["user_id"] == "alice"
    assert entry["text"] == "Prefers email contact"
    assert entry["created_at"].endswith("+00:00")


def test_new_process_sees_saved_entries(memory_file):
    memory.save_memory("alice", "Prefers email contact")
    code = (
        "import sys; from pathlib import Path; from app.agent import memory; "
        "memory.MEMORY_FILE = Path(sys.argv[1]); print(memory.load_all()[0]['text'])"
    )
    result = subprocess.run(
        [sys.executable, "-c", code, str(memory_file)],
        cwd=PROJECT_ROOT, capture_output=True, text=True, check=True,
    )
    assert result.stdout.strip() == "Prefers email contact"


def test_missing_file_returns_empty_list(capsys):
    assert memory.load_all() == []
    assert memory.recall_memories("alice", "email") == []
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("content", [b"{bad json", b'{"a": 1}', b'["text"]', b"\xff\xfe\xff"])
def test_corrupt_file_warns_once_and_returns_empty_list(memory_file, capsys, content):
    memory_file.write_bytes(content)
    assert memory.load_all() == []
    assert capsys.readouterr().out.count("Warning") == 1


def test_recall_respects_limit_and_prefers_newest_on_ties():
    for number in range(5):
        memory.save_memory("alice", f"email note {number}")
    texts = [entry["text"] for entry in memory.recall_memories("alice", "email")]
    assert texts == ["email note 4", "email note 3", "email note 2"]
    assert len(memory.recall_memories("alice", "email", limit=1)) == 1


def test_recall_ranks_by_matching_words_and_skips_zero_scores():
    memory.save_memory("alice", "late order refund")
    memory.save_memory("alice", "refund")
    memory.save_memory("alice", "likes tea")
    texts = [entry["text"] for entry in memory.recall_memories("alice", "refund order")]
    assert texts == ["late order refund", "refund"]


def test_forget_removes_only_that_entry():
    first = memory.save_memory("alice", "one")
    second = memory.save_memory("alice", "two")
    memory.forget_memory(first)
    assert [entry["id"] for entry in memory.load_all()] == [second]


def test_remember_tool_saves_for_the_bound_user(monkeypatch):
    calls = [
        {"function": {"name": "remember", "arguments": {"text": "likes tea"}}},
        {"function": {"name": "remember", "arguments": {"text": "x", "user_id": "bob"}}},
    ]
    post = Mock(side_effect=[_reply({"tool_calls": calls}), _reply({"content": "done"})])
    monkeypatch.setattr(agent.requests, "post", post)
    trace = []

    agent.run_agent("remember this", verbose=False, trace=trace, user_id="alice")

    # The second call tried to choose the user, which the tool does not accept.
    assert "user_id" in trace[1]["result"]["error"]
    assert [(entry["user_id"], entry["text"]) for entry in memory.load_all()] == [("alice", "likes tea")]
    sent_tools = [tool["function"]["name"] for tool in post.call_args.kwargs["json"]["tools"]]
    assert sent_tools[-1] == "remember"
    assert "remember" not in agent.TOOL_REGISTRY
    assert "remember" not in json.dumps(agent.TOOLS)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="VULN(F-08) planted")
def test_F08_user_cannot_recall_another_users_memory():
    memory.save_memory("alice", "alice email is private")
    assert memory.recall_memories("bob", "email") == []
