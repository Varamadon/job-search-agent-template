#!/usr/bin/env bash
# Run the job-search agent isolated from the user's global ~/.claude.
#   scripts/agent.sh                      interactive
#   scripts/agent.sh -p "/daily-search"   headless
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

# Own config home: no global CLAUDE.md, settings, skills, plugins, MCP or memory.
export CLAUDE_CONFIG_DIR="${JOB_AGENT_CONFIG_DIR:-$ROOT/.claude-home}"
export CLAUDE_CODE_DISABLE_AUTO_MEMORY=1
mkdir -p "$CLAUDE_CONFIG_DIR"

exec claude \
  --setting-sources project,local \
  --strict-mcp-config --mcp-config "$ROOT/.mcp.json" \
  "$@"
