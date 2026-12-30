"""Run: python3 .claude/hooks/test_save_chat.py"""
import json
import tempfile
from pathlib import Path

import save_chat as s


def row(kind, text, **extra):
    return json.dumps({"type": kind, "timestamp": "2026-01-02T18:00:00Z", "message": {"content": text}, **extra})


with tempfile.TemporaryDirectory() as tmp:
    s.CHATS = Path(tmp) / "Chats"
    s.CHATS.mkdir()
    log = Path(tmp) / "log.jsonl"
    rows = [
        row("user", "injected", isMeta=True),
        row("user", "<system-reminder>hidden</system-reminder>Quote for a fence: 40 feet?"),
        row("assistant", [{"type": "thinking", "thinking": "private"}, {"type": "text", "text": "Sure."}]),
        row("user", [{"type": "tool_result", "content": "tool noise"}]),
        row("user", "agent noise", origin={"kind": "task-notification"}),
        row("assistant", [{"type": "text", "text": "What is the login code?"}]),
        row("user", "Xy7-22"),
        json.dumps({"type": "attachment", "attachment": {
            "type": "queued_command", "commandMode": "prompt", "prompt": "also add a gate"}}),
        '{"half written',
    ]
    log.write_text("\n".join(rows), encoding="utf-8")

    mine = s.CHATS / "2026-01-02 Quote for a fence 40 feet.md"
    mine.write_text("my own note", encoding="utf-8")
    index = s.CHATS / "Chat Index.md"
    index.write_text("my index text", encoding="utf-8")

    note = s.save("abc", log, "Last reply.")
    text = note.read_text(encoding="utf-8")
    assert mine.read_text() == "my own note" and note != mine
    for wanted in ("Quote for a fence", "Sure.", "also add a gate", "Last reply."):
        assert wanted in text, wanted
    for banned in ("hidden", "injected", "private", "noise", "Xy7-22", "half"):
        assert banned not in text, banned

    log.write_text("\n".join(rows + [row("assistant", [{"type": "text", "text": "Last reply."}])]), encoding="utf-8")
    assert s.save("abc", log, "Last reply.") == note
    assert note.read_text(encoding="utf-8").count("Last reply.") == 1
    assert index.read_text() == f"my index text\n- [[{note.stem}]]\n"

    other = s.save("xyz", log)
    assert other not in (note, mine) and len(list(s.CHATS.glob("*.md"))) == 4

for leak, secret in [
    ("my password is blue horse staple", "horse"), ("**Password:** hunter2", "hunter2"),
    ("DB_PASSWORD=abc.def", "abc.def"), ("password for the wifi is tiger", "tiger"),
    ("set password to hunter2", "hunter2"), ("code is 482913", "482913"), ("code: 482 913", "913"),
    ("482913 is your login code", "482913"), ("my PIN is 1234", "1234"), ("CVV 123", "123"),
    ("card 4242 4242 4242 4242 ok", "4242"), ("key sk-ant-api03-abcdefghijk", "abcdefghijk"),
    ("https://bob:pw99@site.com", "pw99"), ("Authorization: Bearer abcdef123456", "abcdef123456"),
]:
    assert secret not in s.redact(leak), leak
for keep in ("zip code 87031", "Call 505-555-0142 at 9:30", "Quote $12,500 for 2026", "Leave out passwords, codes"):
    assert s.redact(keep) == keep, s.redact(keep)
print("ok")
