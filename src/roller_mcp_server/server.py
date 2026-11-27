from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer
from roller_mcp_server.roller_client import RollerClient

load_dotenv()

mcp = MCPServer("roller")
roller = RollerClient.from_env()

@mcp.tool()
async def roller_aunthenticate(force_refresh: bool = False) -> dict:
  token = await roller.get_token(force_refresh=force_refresh)
  return {
    "authenticated": True,
    "token_type": "Bearer",
    "token_preview": f"{token[:6]}...{token[-4:]}",
    "expires_in_seconds": roller.seconds_until_expiry()
  }
