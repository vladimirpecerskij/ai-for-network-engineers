# Corporate Network Standards (Site-A & Core)
- Primary Syslog Collector IP: 10.0.0.250 (UDP 514).
- Core Router (core-rtr-01) OSPF Router-ID: 10.255.0.1, Backbone Area 0.
- ISP-A Primary Uplink is terminated on core-rtr-01 interface GigabitEthernet0/0/0 with IP 203.0.113.2/30.
- Management plane rule: Telnet is strictly prohibited; only SSHv2 is allowed on VTY lines.
