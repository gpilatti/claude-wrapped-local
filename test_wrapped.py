import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wrapped

with tempfile.TemporaryDirectory() as root:
    rows = [
        {"type": "user", "timestamp": "2025-03-01T10:00:00Z", "sessionId": "s1", "cwd": "/x/<script>evil", "message": {"content": "hi"}},
        {"type": "user", "timestamp": "2025-03-02T10:00:00Z", "sessionId": "s2", "cwd": "/x/b", "message": {"content": [{"type": "tool_result"}]}},
        {"type": "assistant", "timestamp": "2025-03-02T10:00:01Z", "sessionId": "s2", "message": {"id": "m1", "model": "claude-x", "usage": {"output_tokens": 5}, "content": [{"type": "tool_use", "name": "Bash"}]}},
        {"type": "assistant", "timestamp": "2025-03-02T10:00:02Z", "sessionId": "s2", "message": {"id": "m1", "model": "claude-x", "usage": {"output_tokens": 5}, "content": []}},
        {"type": "user", "timestamp": "2024-03-01T10:00:00Z", "sessionId": "s0", "message": {"content": "old"}},
    ]
    with open(os.path.join(root, "a.jsonl"), "w") as f:
        f.write("\n".join(map(json.dumps, rows)) + "\nnot json\n")
    st = wrapped.stats(wrapped.load(root, 2025))
    assert st["prompts"] == 1 and st["replies"] == 1 and st["sessions"] == 2, st
    assert st["tokens"]["output_tokens"] == 5 and st["top_tools"] == [("Bash", 1)]
    assert st["longest_streak"] == 2, st
    page = wrapped.render(st, 2025)
    assert "<script>evil" not in page and "&lt;script&gt;evil" in page
    assert "http" not in page.replace("http-equiv", "")  # no external requests
    assert wrapped.stats(wrapped.load(root, 2025), anon=True)["top_projects"][0][0] == "project 1"
print("ok")
