#!/bin/sh
# Wrapper for guard_outbound.py: reads the hook JSON from stdin and pipes it to Python.
# Note: in some Claude desktop app versions on Windows the hook gets an EMPTY stdin pipe (0 bytes,
# no env var with the input) — a Claude Code issue, not fixable here. The guard then fails closed.
input=$(cat)
printf '%s' "$input" | python3 -I "$(dirname "$0")/guard_outbound.py"
