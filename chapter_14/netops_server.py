from mcp.server.fastmcp import FastMCP

# Создаём MCP-сервер (совместимо с актуальным mcp Python SDK)
mcp = FastMCP("netops-read-only")

INVENTORY = {
    "core-rtr-01": {"role": "core", "platform": "cisco_ios", "ip": "10.255.0.1"},
    "edge-rtr-02": {"role": "edge", "platform": "cisco_ios", "ip": "10.255.0.2"},
}

@mcp.tool()
def list_devices() -> list[dict]:
    """Return approved network devices from inventory."""
    return [{"name": k, **v} for k, v in INVENTORY.items()]

@mcp.tool()
def get_bgp_summary(device: str) -> str:
    """Get read-only BGP neighbor summary for an approved device."""
    if device not in INVENTORY:
        raise ValueError(f"Access denied: '{device}' is not in approved inventory.")
    if device == "edge-rtr-02":
        return "Neighbor 203.0.113.1 | AS 65001 | State: Active (TCP 179 refused)"
    return "Neighbor 10.0.0.2 | AS 65000 | State: Established"

@mcp.resource("standards://hardening")
def get_hardening_standard() -> str:
    """Corporate Cisco IOS security hardening baseline."""
    return "1. SSHv2 only (no Telnet). 2. No HTTP server. 3. Central syslog 10.0.0.250."

@mcp.prompt()
def troubleshoot_bgp(device: str, neighbor: str) -> str:
    """Standard workflow prompt for BGP session troubleshooting."""
    return f"Diagnose BGP session to neighbor {neighbor} on {device}. Use read-only MCP tools first."

if __name__ == "__main__":
    mcp.run(transport="stdio")
