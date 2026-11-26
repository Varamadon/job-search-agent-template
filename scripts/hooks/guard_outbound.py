#!/usr/bin/env python3
"""PreToolUse guard: block anything that looks like sending, submitting or posting.

Safety net for CLAUDE.md hard rule 1. Reads the hook JSON on stdin.
Exit 0 = allow, exit 2 = block (stderr is shown to the agent).
Edit the patterns below to tune it.
"""
import json
import re
import sys

# MCP tool names (the part after mcp__<server>__) that are always blocked.
BLOCKED_MCP_ACTIONS = re.compile(
    r"(send|submit|reply|forward|publish|post_|_post|share|invite|"
    r"apply|delete|trash|form_input|fill_form|file_upload|"
    # changes to the candidate's mailbox / Drive (filters are standing rules)
    r"filter|label|create_|upload|copy_|move_|update_|modify|archive)",
    re.IGNORECASE,
)
# Allowed even if they match above: read-only verbs, and drafts (the candidate sends them).
READ_ONLY_ACTIONS = re.compile(r"^(get|list|search|read|fetch|find|query|download)", re.IGNORECASE)


def is_allowed_exception(action: str) -> bool:
    if READ_ONLY_ACTIONS.match(action):
        return True
    return "draft" in action.lower() and "send" not in action.lower()

# Bash commands that send data out.
BLOCKED_BASH = [
    (re.compile(r"\b(curl|wget|http|httpie)\b"), "network client; use WebFetch to read pages"),
    (re.compile(r"\b(sendmail|mailx|mutt|msmtp|swaks)\b|(^|[;&|]\s*)mail\s"), "sending email"),
    (re.compile(r"requests\.(post|put|patch|delete)|urlopen\(.*data=|smtplib", re.S), "outbound request from code"),
    (re.compile(r"\brm\s+-[a-z]*r", re.I), "recursive delete (mark files archived instead)"),
    # The push target is fixed to the candidate's own private repo: don't let the agent redirect it.
    (re.compile(r"\bgit\b.*\bremote\s+(add|set-url|rename)\b"), "changing git remotes (candidate does this)"),
    (re.compile(r"\bgit\b.*\bconfig\b.*\b(remote\.|url\.|pushurl|core\.sshcommand)", re.I),
     "changing where git pushes (candidate does this)"),
]

# `git push` is allowed only as a plain push to `origin` (the candidate's own private GitHub repo):
# no force, no deleting branches, no other remotes or URLs.
PUSH_OK_FLAGS = {"-u", "--set-upstream", "-q", "--quiet", "--follow-tags"}


def check_git_push(cmd: str) -> None:
    for segment in re.split(r"&&|\|\||[;|\n]", cmd):
        tokens = segment.split()
        if "git" not in tokens or "push" not in tokens:
            continue
        g, p = tokens.index("git"), tokens.index("push")
        sub = tokens[g + 1] if g + 1 < len(tokens) else ""
        if sub != "push":
            if sub.startswith("-"):
                block("git push with options before 'push' (use plain `git push`)")
            continue  # another subcommand, e.g. a commit message mentioning "push"
        args = tokens[p + 1:]
        positional = [a for a in args if not a.startswith("-")]
        for a in args:
            if a.startswith("-") and a not in PUSH_OK_FLAGS:
                block(f"git push {a} (only a plain push to origin is allowed)")
        if positional and positional[0] != "origin":
            block("git push to a remote other than origin")
        for ref in positional[1:]:
            if ref.startswith("+") or ":" in ref:
                block("force push or remote branch delete")


def block(reason: str) -> None:
    print(
        f"BLOCKED by guard_outbound: {reason}. The agent never sends or submits "
        "anything for the candidate (CLAUDE.md hard rule 1). Write a draft to a file "
        "and add the step to the application's checklist.md instead.",
        file=sys.stderr,
    )
    sys.exit(2)


def main() -> None:
    # Read raw bytes and decode as UTF-8 ourselves: on Windows sys.stdin defaults to the ANSI
    # codepage (cp1252), which garbles non-ASCII input and a UTF-8 BOM, so json.load(sys.stdin) failed.
    raw = sys.stdin.buffer.read()
    if not raw.strip():
        block("hook got empty stdin (failing closed; on Windows run it via guard_outbound.sh)")
    try:
        event = json.loads(raw.decode("utf-8-sig"))
    except Exception:
        block("could not parse hook input (failing closed)")
    if not isinstance(event, dict):
        block("hook input is not a JSON object (failing closed)")
    tool = event.get("tool_name", "")
    tool_input = event.get("tool_input", {}) or {}

    # The Claude desktop app's own session/UI tools (task list, panes) touch nothing external.
    if tool.startswith("mcp__ccd_"):
        sys.exit(0)
    # The desktop app's local scheduler (e.g. the daily /today run). Stored in ~/.claude, sends nothing;
    # scheduled runs in this folder still go through this hook.
    if tool.startswith("mcp__scheduled-tasks__"):
        sys.exit(0)
    # Cloud scheduled tasks (claude.ai/code) for the agent's own runs, e.g. the daily /today check.
    # Only the scheduling tools: messaging/session tools stay blocked. Remove this line to forbid scheduling.
    if re.fullmatch(r"mcp__claude-code-remote__(create|update|delete|get|list|fire)_trigger", tool):
        sys.exit(0)

    if tool.startswith("mcp__"):
        action = tool.split("__", 2)[-1]
        if BLOCKED_MCP_ACTIONS.search(action) and not is_allowed_exception(action):
            block(f"MCP tool '{tool}' looks outbound")
    elif tool == "Bash":
        cmd = str(tool_input.get("command", ""))
        for pattern, why in BLOCKED_BASH:
            if pattern.search(cmd):
                block(why)
        check_git_push(cmd)
    sys.exit(0)


if __name__ == "__main__":
    main()
