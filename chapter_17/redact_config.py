import re
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

SECRET_LINE_RE = re.compile(
    r"^\s*(enable\s+secret|enable\s+password|username\s+\S+\s+(?:secret|password)|"
    r"snmp-server\s+community|crypto\s+isakmp\s+key|password\s+\d+)\b.*$",
    re.IGNORECASE,
)
HOSTNAME_RE = re.compile(r"^hostname\s+(\S+)", re.MULTILINE)
IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")

class ConfigRedactor:
    """Вырезает секреты и заменяет IP/hostnames на стабильные псевдонимы перед отправкой в LLM."""
    def __init__(self):
        self.forward: dict[str, str] = {}
        self.reverse: dict[str, str] = {}
        self._ip_idx = 1
        self._host_idx = 1

    def _alias_ip(self, match: re.Match) -> str:
        ip = match.group(0)
        # Не маскируем стандартные маски подсетей и wildcard-маски для сохранения смысла конфигурации
        if ip.startswith(("255.", "0.0.0.")):
            return ip
        if ip not in self.forward:
            token = f"IP_{self._ip_idx}"
            self._ip_idx += 1
            self.forward[ip] = token
            self.reverse[token] = ip
        return self.forward[ip]

    def redact(self, config_text: str) -> str:
        cleaned_lines = []
        for line in config_text.splitlines():
            if SECRET_LINE_RE.match(line):
                cleaned_lines.append("! [REDACTED SECRET LINE]")
            else:
                cleaned_lines.append(line)
        text = "\n".join(cleaned_lines)

        def _alias_host(m: re.Match) -> str:
            host = m.group(1)
            if host not in self.forward:
                token = f"HOST_{self._host_idx}"
                self._host_idx += 1
                self.forward[host] = token
                self.reverse[token] = host
            return f"hostname {self.forward[host]}"

        text = HOSTNAME_RE.sub(_alias_host, text)
        text = IPV4_RE.sub(self._alias_ip, text)
        return text

    def restore(self, ai_reply: str) -> str:
        """Возвращает реальные IP и имена устройств в ответе модели локально для инженера."""
        result = ai_reply
        for alias, original in sorted(self.reverse.items(), key=lambda x: len(x[0]), reverse=True):
            result = result.replace(alias, original)
        return result

RAW_SENSITIVE_CONFIG = """
hostname core-msk-01
!
enable secret 9 $9$aBcDeFgHiJkLmNoPqRsTuVwXyZ
!
interface GigabitEthernet0/0/0
 description UPLINK-ISP
 ip address 203.0.113.2 255.255.255.252
!
router bgp 65001
 neighbor 203.0.113.1 remote-as 65000
!
snmp-server community SuperSecretRO RO
""".strip()

if __name__ == "__main__":
    redactor = ConfigRedactor()
    sanitized = redactor.redact(RAW_SENSITIVE_CONFIG)

    print("=== 1. Sanitized Config (Safe to send to external LLM) ===")
    print(sanitized)
    print("\n=== 2. Local Mapping Table (Never leaves perimeter) ===")
    print(redactor.forward)

    prompt = (
        "Briefly explain the BGP neighbor and uplink interface IP in this anonymized Cisco config:\n\n"
        f"{sanitized}"
    )
    ai_anon_reply = chat(prompt, temperature=0.0, max_tokens=150)
    print("\n=== 3. Raw AI Reply (With Pseudonyms) ===")
    print(ai_anon_reply)

    print("\n=== 4. Restored Reply for Engineer (Local De-anonymization) ===")
    print(redactor.restore(ai_anon_reply))
