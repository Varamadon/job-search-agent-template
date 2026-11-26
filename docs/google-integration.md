# Google (Gmail + Drive) integration — research and plan

Researched November 2026; check the linked docs, this moves fast. Goal: read-only access to Gmail (and Drive)
for the agent, so `/today` can pick up replies, interview invites and rejections, and `setup` can import documents.

**Short version:** if you use the agent in claude.ai/code, the Claude desktop app, or as a cloud scheduled task, just
add the Gmail (and Drive) connectors in your Claude settings — option A below. The rest of this page is for
running it from the plain CLI (`scripts/agent.sh`) or from cron on your own machine.

## Options

| | A. claude.ai connectors | B. Google's official MCP endpoints | C. Self-hosted `workspace-mcp` (recommended) |
|---|---|---|---|
| What | Gmail / Drive connectors in the Claude app | `gmailmcp.googleapis.com/mcp/v1`, `drivemcp.googleapis.com/mcp/v1` in `.mcp.json` with own OAuth client | Open-source MCP server (MIT, ~3.5k★) run by Claude Code over stdio, calling the normal Gmail/Drive APIs |
| Personal @gmail.com | ✅ | ❌ in practice — your Cloud project must be in the Workspace Developer Preview Program, which asks for a Workspace account | ✅ works with free Google accounts |
| Works in `agent.sh` / headless / server | ❌ tied to the claude.ai account; excluded by `--strict-mcp-config` | ✅ technically | ✅ |
| Setup effort | none | Cloud project + preview enrolment | Cloud project + OAuth client (~20 min, once) |
| Can it send email? | Gmail tools include `forward`; guard hook blocks | no send tool | no — we only grant read-only scopes |

**Why B is out:** Google says the Gmail and Drive MCP servers are "Developer Preview".
Calls fail with "requires that your Google Cloud project is enrolled in the Google Workspace
Developer Preview Program", and enrolment needs a Workspace account. The preview terms also
allow Google to use data passed through pre-GA APIs. The claude.ai connector works only
because Anthropic's own project is enrolled.

## Recommendation

1. **claude.ai/code, desktop app, cloud scheduled tasks:** option A. The guard hook blocks every Gmail tool that
   isn't read-only (send, forward, label, trash...), and CLAUDE.md forbids sending anyway.
2. **Plain CLI / cron on your own machine: option C.**
   - Create your own Google Cloud project → enable Gmail API + Drive API → OAuth consent screen
     (External, add yourself) → **publish to "In production"** (in "Testing", refresh tokens
     expire after 7 days, which would break cron) → OAuth client.
   - Request **only** `gmail.readonly` and `drive.readonly`. Then the token itself cannot send,
     modify or share anything. That guarantee is stronger than our guard hook.
   - Unverified app + restricted Gmail scope: for your own account you click through the
     "Google hasn't verified this app" screen once. *(Not verified yet — confirm during setup.)*
   - Add to `.mcp.json` as a stdio server, pinned version, `--read-only`, tools `gmail drive`:
     ```json
     "google": {
       "command": "uvx",
       "args": ["workspace-mcp==<pinned>", "--tools", "gmail", "drive", "--read-only"],
       "env": {
         "GOOGLE_OAUTH_CLIENT_ID": "${GOOGLE_OAUTH_CLIENT_ID}",
         "GOOGLE_OAUTH_CLIENT_SECRET": "${GOOGLE_OAUTH_CLIENT_SECRET}"
       }
     }
     ```
     Client ID/secret come from a git-ignored `.env` loaded by `scripts/agent.sh`; tokens are
     kept in a git-ignored folder in the repo. *(Exact flags and env var names are to be confirmed
     against the server's docs when installing.)*
   - **Moving to another machine:** the same `.mcp.json` and OAuth client. Either copy the token file
     or authorise once over `ssh -t`.
   - Fallback if `workspace-mcp` turns out awkward: a small, auditable `scripts/google_read.py`
     using `google-api-python-client` with the same read-only scopes, called via Bash.

## Relevant Claude Code facts (from the MCP docs)

- `claude -p` cannot run an OAuth flow. Authorise interactively first; tokens refresh automatically.
- Remote HTTP MCP with a pre-registered client: `.mcp.json` `"oauth": {"clientId", "callbackPort", "scopes"}`,
  secret passed via `--client-secret` (stored in keychain / credentials file), redirect
  `http://localhost:PORT/callback`. `claude mcp login <name> --no-browser` handles machines without a browser.
- `.mcp.json` expands `${VAR}` / `${VAR:-default}` in `command`, `args`, `env`, `url`, `headers`.

## Sources
- Gmail MCP server config: https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server
- Drive MCP server config: https://developers.google.com/workspace/drive/api/guides/configure-mcp-server
- Workspace Developer Preview Program: https://developers.google.com/workspace/preview
- Preview-enrolment failure with Gmail MCP: https://github.com/paperclipai/paperclip/issues/14663
- Claude Code MCP docs: https://code.claude.com/docs/en/mcp
- workspace-mcp: https://github.com/taylorwilsdon/google_workspace_mcp
- OAuth testing-mode 7-day expiry: https://support.google.com/cloud/answer/10311615
