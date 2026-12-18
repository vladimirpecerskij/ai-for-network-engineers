from ntc_templates.parse import parse_output

CISCO_RAW = """
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     10.0.0.1        YES manual up                    up
GigabitEthernet0/1     192.168.10.1    YES manual down                  down
GigabitEthernet0/2     unassigned      YES unset  administratively down down
""".strip()

JUNOS_RAW = """
user@edge-rtr-01> show interfaces terse
Interface               Admin Link Proto    Local                 Remote
ge-0/0/0                up    up
ge-0/0/0.0              up    up   inet     10.0.0.2/30
ge-0/0/1                up    down
ge-0/0/1.0              up    down inet     172.16.50.1/24
""".strip()

def parse_and_normalise_cisco(raw: str) -> list[dict]:
    """Разбирает Cisco CLI через NTC-Templates и приводит к единой схеме."""
    rows = parse_output(platform="cisco_ios", command="show ip interface brief", data=raw)
    normalised = []
    for r in rows:
        ip = r["ip_address"]
        normalised.append({
            "vendor": "cisco_ios",
            "name": r["interface"],
            "ip": None if ip.lower() == "unassigned" else ip,
            "up": r["status"].lower() == "up" and r.get("proto", r.get("protocol", "")).lower() == "up",
        })
    return normalised

def parse_and_normalise_junos(raw: str) -> list[dict]:
    """Разбирает Junos CLI через NTC-Templates и приводит к той же единой схеме."""
    rows = parse_output(platform="juniper_junos", command="show interfaces terse", data=raw)
    normalised = []
    for r in rows:
        # Оставляем логические юниты с IP или физические интерфейсы с точкой
        if "." not in r["interface"]:
            continue
        raw_ip = r.get("local", "")
        ip = raw_ip.split("/")[0] if raw_ip else None
        normalised.append({
            "vendor": "juniper_junos",
            "name": r["interface"],
            "ip": ip,
            "up": r["admin"].lower() == "up" and r["link"].lower() == "up",
        })
    return normalised

if __name__ == "__main__":
    fleet_interfaces = parse_and_normalise_cisco(CISCO_RAW) + parse_and_normalise_junos(JUNOS_RAW)
    print("=== Unified Multi-Vendor Interface Model ===")
    for item in fleet_interfaces:
        print(" -", item)
