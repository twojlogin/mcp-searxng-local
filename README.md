# mcp-searxng-local

[![mcp-searxng-local MCP server – quality and maintenance score on Glama](https://glama.ai/mcp/servers/twojlogin/mcp-searxng-local/badges/score.svg)](https://glama.ai/mcp/servers/twojlogin/mcp-searxng-local)

Small MCP (Model Context Protocol) server that exposes web search from a local [SearXNG](https://github.com/searxng/searxng) instance as an MCP tool.

- No external API keys
- Uses your local SearXNG JSON API (`/search?format=json`)
- Runs over stdio (works with OpenCode and other MCP clients)

## Requirements

- Python 3.12+
- [uv](https://github.com/astral-sh/uv)
- A running local SearXNG instance (default: `http://127.0.0.1:8888`)

## Tools

### `web_search`

Search the web via local SearXNG.

Parameters:
- `query` (string, required) – search query
- `categories` (string, optional) – comma-separated categories, e.g. `general`, `news`, `images`
- `engines` (string, optional) – comma-separated engines, e.g. `duckduckgo,google`
- `language` (string, optional, default `auto`)
- `pageno` (int, optional, default `1`)
- `time_range` (string, optional) – `day`, `month`, or `year`
- `safesearch` (int, optional, default `0`) – `0` off, `1` moderate, `2` strict
- `max_results` (int, optional, default `10`)

### `list_engines`

List enabled engines/categories from the local SearXNG instance (via `/config`).

Parameters:
- `categories` (string, optional) – comma-separated category filter
- `enabled_only` (bool, optional, default `true`)

## Run manually

```bash
SEARXNG_URL=http://127.0.0.1:8888 uv run --directory /path/to/mcp-searxng-local mcp-searxng-local
```

## OpenCode config

Add to your `opencode.jsonc` (global or project):

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "searxng": {
        "type": "local",
        "command": [
          "uv",
          "run",
          "--directory",
          "/path/to/mcp-searxng-local",
          "mcp-searxng-local"
        ],
        "environment": {
          "SEARXNG_URL": "http://127.0.0.1:8888"
        },
        "timeout": {
          "startup": 15000
        }
      }
    }
  }
}
```

Make sure SearXNG is running before using the tool.

## License

MIT

<!-- mcp-name: io.github.twojlogin/mcp-searxng-local -->
