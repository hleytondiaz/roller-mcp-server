# roller-mcp-server

MCP server for the [ROLLER](https://roller.app) API.

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)
- ROLLER API credentials (client ID and secret)

## Setup

```bash
git clone https://github.com/hleytondiaz/roller-mcp-server.git
cd roller-mcp-server
uv sync
cp .env.example .env
```

Fill in `.env`:

| Variable               | Description                                      |
| ---------------------- | ------------------------------------------------ |
| `ROLLER_BASE_URL`      | API base URL, e.g. `https://api.play.roller.app` |
| `ROLLER_CLIENT_ID`     | Your ROLLER client ID                            |
| `ROLLER_CLIENT_SECRET` | Your ROLLER client secret                        |

## Usage

**Claude Code**

```bash
claude mcp add roller -- uv --directory /absolute/path/to/roller-mcp-server run roller-mcp-server
```

**MCP Inspector** (for testing)

```bash
npx @modelcontextprotocol/inspector@latest uv run roller-mcp-server
```

## Tools

| Tool                  | Description                                                                                                 |
| --------------------- | ----------------------------------------------------------------------------------------------------------- |
| `roller_authenticate` | Gets and caches a ROLLER access token. Other tools reuse it automatically and refresh it before it expires. |

## License

MIT

---

Not affiliated with or endorsed by ROLLER.
