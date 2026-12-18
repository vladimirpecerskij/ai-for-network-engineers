import subprocess
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("live-containerlab-netops")

NODES = {
    "r1": "clab-ai-net-lab-r1",
    "r2": "clab-ai-net-lab-r2",
}

@mcp.tool()
def list_live_routers() -> list[str]:
    """List running routers in the Containerlab topology."""
    return list(NODES.keys())

@mcp.tool()
def get_live_ospf(router: str) -> str:
    """Run 'show ip ospf neighbor' on a live Containerlab router."""
    if router not in NODES:
        raise ValueError(f"Unknown router '{router}'. Allowed: {list(NODES.keys())}")
    res = subprocess.run(
        ["docker", "exec", NODES[router], "vtysh", "-c", "show ip ospf neighbor"],
        capture_output=True, text=True, check=True
    )
    return res.stdout.strip()

@mcp.tool()
def get_live_bgp(router: str) -> str:
    """Run 'show ip bgp summary' on a live Containerlab router."""
    if router not in NODES:
        raise ValueError(f"Unknown router '{router}'. Allowed: {list(NODES.keys())}")
    res = subprocess.run(
        ["docker", "exec", NODES[router], "vtysh", "-c", "show ip bgp summary"],
        capture_output=True, text=True, check=True
    )
    return res.stdout.strip()

if __name__ == "__main__":
    mcp.run(transport="stdio")
