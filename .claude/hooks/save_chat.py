"""Claude Code Stop hook: saves the session's chat text to Chats/ as one markdown note."""
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

CHATS = Path(__file__).resolve().parents[2] / "Chats"
GONE = "[removed]"

SYSTEM_TAGS = re.compile(
    r"<(system-reminder|local-command-[a-z]+|command-message|task-notification|"
    r"user-prompt-submit-hook|ide_[a-z_]+|bash-(?:stdout|stderr))\b[^>]*>.*?</\1>", re.S)
COMMAND_TAGS = re.compile(r"</?(?:command-name|command-args|bash-input)>")

# shortcut: secrets are found by pattern, so an unlabelled password in a sentence gets through;
# upgrade to a real secret scanner if that ever matters.
SECRET_WORD = (r"(?:password|passwd|pwd|passcode|passphrase|api[ _-]?key|secret[ _-]?key|client[ _-]?secret|"
               r"secret|(?:access|auth|refresh)[ _-]?token|token)")
CODE_WORD = r"(?:verification|security|login|log-in|sign-in|one-time|confirmation|2fa|otp|cvv|cvc|pin)"
REST = r"[^\n]+?(?=[.,;!?]?(?:\n|$)|[.,;!?]\s)"
SECRETS = [(re.compile(p, re.I | re.S), r) for p, r in [
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)", GONE),
    (r"(://[^\s:/@]+:)[^\s@/]+@", rf"\1{GONE}@"),
    (r"\b(Bearer\s+)[\w.~+/=-]{8,}", rf"\1{GONE}"),
    (r"\b(?:sk|pk|rk|ghp|gho|ghs|ghu|github_pat|xox[a-z]|whsec)[-_][\w-]{10,}", GONE),
    (r"\b(?:AKIA[A-Z0-9]{16}|AIza[\w-]{30,}|eyJ[\w-]+\.[\w-]+\.[\w-]*)", GONE),
    (rf"((?<![a-z]){SECRET_WORD}(?:\s+(?:for|to|on)\s[^\n.:=]{{1,40}}?)?[*\"'`]*\s*(?:[:=]|\b(?:is|was)\b:?)[*\s]*)"
     + REST, rf"\1{GONE}"),
    (rf"((?<![a-z]){SECRET_WORD}\s+(?:to\s+)?[\"'`]?)(?=\S*\d)\S+", rf"\1{GONE}"),
    (rf"(\b{CODE_WORD}\b[^\n\d]{{0,30}}?)\d[\d -]{{1,8}}\d\b", rf"\1{GONE}"),
    (r"((?<!zip )(?<!area )\bcode[*\"'`]*\s*(?:is|was|[:=])?[*\"'`\s]*(?:[a-z]-)?)\d(?:[ -]?\d){3,7}\b", rf"\1{GONE}"),
    (r"\b\d{4,8}(?=\s+is\s+(?:my|your|the)\b[^\n]{0,30}\b(?:code|pin|password)\b)", GONE),
]]
LONG_KEY = re.compile(r"\b(?:[0-9a-f]{32,}|(?=[\w-]*[a-z])(?=[\w-]*[A-Z])(?=[\w-]*\d)[\w-]{32,})\b")
CARD = re.compile(r"\b\d(?:[ -]?\d){12,18}\b")
ASKS_SECRET = re.compile(rf"{SECRET_WORD}|{CODE_WORD}|\bcode\b", re.I)


def hide_card(match):
    digits = [int(c) for c in match[0] if c.isdigit()][::-1]
    luhn = sum(digits[::2]) + sum(sum(divmod(d * 2, 10)) for d in digits[1::2])
    return match[0] if luhn % 10 else GONE


def redact(text):
    text = CARD.sub(hide_card, text)
    for pattern, replacement in SECRETS:
        text = pattern.sub(replacement, text)
    return LONG_KEY.sub(GONE, text)


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n\n".join(b["text"] for b in content or [] if b.get("type") == "text")


def read_turns(transcript, last_reply=""):
    """Returns ([(speaker, text), ...], first timestamp), secrets still in."""
    turns, started = [], None

    def add(who, text):
        if text.strip():
            turns.append((who, text.strip()))

    for line in transcript.read_text(encoding="utf-8").splitlines():
        try:
            entry = json.loads(line)
        except ValueError:
            continue  # a line still being written
        if entry.get("isMeta") or entry.get("isSidechain") or entry.get("isCompactSummary"):
            continue
        kind, message = entry.get("type"), entry.get("message") or {}
        if kind == "assistant" and message.get("model") != "<synthetic>":
            add("Claude", text_of(message.get("content")))
            continue
        attachment = entry.get("attachment") or {}
        if kind == "user":
            source, content = entry, message.get("content")
        elif attachment.get("type") == "queued_command" and attachment.get("commandMode", "prompt") == "prompt":
            source, content = attachment, attachment.get("prompt")  # typed while Claude was working
        else:
            continue
        if source.get("isMeta") or (source.get("origin") or {}).get("kind", "human") != "human":
            continue
        text = COMMAND_TAGS.sub(" ", SYSTEM_TAGS.sub("", text_of(content)))
        if text.strip():
            started = started or entry.get("timestamp")
        add("Me", text)

    # The transcript can lag behind the reply that triggered this hook.
    latest = ""
    for who, text in turns:
        latest = latest + text if who == "Claude" else ""
    if "".join(last_reply.split()) not in "".join(latest.split()):
        add("Claude", last_reply)
    return turns, started


def redact_turns(turns):
    """Hides secrets, then joins back-to-back messages from the same speaker."""
    clean, asked, previous = [], False, None
    for who, text in turns:
        if who == "Claude":
            asked = bool(ASKS_SECRET.search(text)) or (asked and previous == "Claude")
        # A one-word answer such as "482913" or "Hunter2!" to a question about a code or password.
        bare = who == "Me" and re.fullmatch(r"\S*\d\S*", text)
        text = GONE if bare and (asked or re.fullmatch(r"\d{4,8}", text)) else redact(text)
        if who == previous:
            clean[-1][1] += "\n\n" + text
        else:
            clean.append([who, text])
        previous = who
    return clean


def topic_of(turns):
    first = next(text for who, text in turns if who == "Me")
    first = re.sub(r'@"[^"]*"|@\S+', "", first).strip() or "Chat"
    words = re.sub(r'[\\/:*?"<>|#^\[\]`]', " ", first.splitlines()[0]).split()[:8]
    return " ".join(words)[:60].strip(" .,") or "Chat"


def find_note(session):
    for path in CHATS.rglob("*.md"):
        with path.open(encoding="utf-8", errors="replace") as f:
            head = f.read(500)
        if head.startswith("---\n") and f"\nsession: {session}\n" in head.split("\n---\n")[0] + "\n":
            return path


def save(session, transcript, last_reply=""):
    turns, started = read_turns(transcript, last_reply)
    if not started:
        return None
    turns = redact_turns(turns)
    day = datetime.fromisoformat(started.replace("Z", "+00:00")).astimezone().date()
    topic = topic_of(turns)

    CHATS.mkdir(exist_ok=True)
    note = find_note(session)
    if not note:
        name, n = f"{day} {topic}", 2
        note = CHATS / f"{name}.md"
        while note.exists():
            note, n = CHATS / f"{name} ({n}).md", n + 1

    body = "\n\n".join(f"## {who}\n\n{text}" for who, text in turns)
    temp = note.with_name(f".{session}.tmp")
    temp.write_text(f"---\ndate: {day}\nsession: {session}\n---\n# {topic}\n\n{body}\n", encoding="utf-8")
    os.replace(temp, note)

    index = CHATS / "Chat Index.md"
    if not index.exists():
        index.write_text("# Chat Index\n\n", encoding="utf-8")
    listed = index.read_text(encoding="utf-8")
    if f"[[{note.stem}]]" not in listed:
        with index.open("a", encoding="utf-8") as f:
            f.write(("" if listed.endswith("\n") else "\n") + f"- [[{note.stem}]]\n")
    return note


if __name__ == "__main__":
    hook = json.loads(sys.stdin.buffer.read())
    save(hook["session_id"], Path(hook["transcript_path"]).expanduser(), hook.get("last_assistant_message") or "")
