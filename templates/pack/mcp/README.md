# MCP setup

Describe why each server is needed, the tools it exposes, its trusted source,
and the minimum permissions it requires. Keep credentials out of this pack;
reference environment-variable names instead.

## Codex

Merge a reviewed snippet into the trusted project's `.codex/config.toml`:

```toml
[mcp_servers.server-name]
command = "server-command"
args = ["server-argument"]
env_vars = ["SERVER_API_KEY"]
```

For an HTTP server, replace `command`, `args`, and `env_vars` with its `url`
and `bearer_token_env_var` settings as appropriate.

## Claude Code

Merge a reviewed snippet into the project's `.mcp.json`:

```json
{
  "mcpServers": {
    "server-name": {
      "command": "server-command",
      "args": ["server-argument"],
      "env": {
        "SERVER_API_KEY": "${SERVER_API_KEY}"
      }
    }
  }
}
```

Replace the example values and remove unused fields. Review the command before
approving the server; a repository-scoped MCP configuration can launch local
processes.
