import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv()
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
LOCAL_MODEL = os.environ.get("LOCAL_MODEL", "qwen2.5:0.5b")

# Узкие read-only инструменты (стр. 175)
ALLOWED_HOSTS = {"edge-rtr-02", "core-rtr-01"}

def get_bgp_summary(device: str) -> str:
    if device not in ALLOWED_HOSTS:
        return f"ERROR: Host '{device}' is not in ALLOWED_HOSTS."
    if device == "edge-rtr-02":
        return "Neighbor 203.0.113.1 | AS 65001 | State: Active (TCP 179 connection refused) | Interface: Gi0/0/1"
    return "Neighbor 10.0.0.2 | AS 65000 | State: Established"

def get_interface_status(device: str, interface: str) -> str:
    if device not in ALLOWED_HOSTS:
        return f"ERROR: Host '{device}' is not in ALLOWED_HOSTS."
    if device == "edge-rtr-02" and "0/0/1" in interface:
        return "GigabitEthernet0/0/1 is up, line protocol is up | IP: 203.0.113.2/30 | MTU 1500"
    return f"{interface} is up, line protocol is up"

def propose_change(device: str, config: str, rollback: str, verify_cmd: str) -> str:
    """Approval Gate: сохраняет предложение для инженера, но НЕ применяет на устройство (стр. 180)."""
    proposal = {
        "status": "PENDING_HUMAN_APPROVAL",
        "device": device,
        "proposed_config": config,
        "rollback_plan": rollback,
        "verification_command": verify_cmd,
    }
    return json.dumps(proposal, indent=2)

# Описание инструментов в формате Ollama / OpenAI Tool Calling
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_bgp_summary",
            "description": "Get read-only BGP neighbor summary for an approved Cisco router.",
            "parameters": {
                "type": "object",
                "properties": {"device": {"type": "string", "enum": ["edge-rtr-02", "core-rtr-01"]}},
                "required": ["device"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_interface_status",
            "description": "Get read-only interface status and IP address on a Cisco router.",
            "parameters": {
                "type": "object",
                "properties": {
                    "device": {"type": "string", "enum": ["edge-rtr-02", "core-rtr-01"]},
                    "interface": {"type": "string"},
                },
                "required": ["device", "interface"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "propose_change",
            "description": "Submit a configuration change proposal with rollback and verification for human approval.",
            "parameters": {
                "type": "object",
                "properties": {
                    "device": {"type": "string"},
                    "config": {"type": "string"},
                    "rollback": {"type": "string"},
                    "verify_cmd": {"type": "string"},
                },
                "required": ["device", "config", "rollback", "verify_cmd"],
            },
        },
    },
]

DISPATCHER = {
    "get_bgp_summary": get_bgp_summary,
    "get_interface_status": get_interface_status,
    "propose_change": propose_change,
}

def audit_log(entry: dict):
    log_file = Path(__file__).resolve().parent / "agent_audit.log"
    entry["ts"] = datetime.now(timezone.utc).isoformat()
    with log_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

def run_bounded_agent(goal: str, max_steps: int = 4):
    messages = [
        {
            "role": "system",
            "content": (
                "You are a bounded network triage agent. Use read-only tools to diagnose the issue. "
                "When you find the root cause, explain it concisely. Never invent tool outputs."
            ),
        },
        {"role": "user", "content": goal},
    ]

    for step in range(1, max_steps + 1):
        print(f"\n--- Step {step}/{max_steps} (Think) ---")
        resp = requests.post(
            f"{OLLAMA_HOST}/api/chat",
            timeout=120,
            json={
                "model": LOCAL_MODEL,
                "stream": False,
                "tools": TOOLS_SCHEMA,
                "options": {"temperature": 0.0, "repeat_penalty": 1.15},
                "messages": messages,
            },
        )
        resp.raise_for_status()
        msg = resp.json()["message"]
        messages.append(msg)

        tool_calls = msg.get("tool_calls") or []
        if not tool_calls:
            print("[Final Agent Diagnosis]:")
            print(msg.get("content", "").strip())
            return

        for call in tool_calls:
            fn_name = call["function"]["name"]
            fn_args = call["function"].get("arguments", {})
            print(f"[Act] Calling tool: {fn_name}({fn_args})")

            # Детерминированная проверка в Dispatcher
            if fn_name not in DISPATCHER:
                obs = f"BLOCKED: Tool '{fn_name}' is not in allow-list."
            else:
                try:
                    obs = DISPATCHER[fn_name](**fn_args)
                except TypeError as e:
                    obs = f"ARGUMENT ERROR: {e}. Please call {fn_name} again with all required arguments."

            print(f"[Observe] {obs}")
            audit_log({"step": step, "tool": fn_name, "args": fn_args, "output": obs})
            messages.append({"role": "tool", "content": obs})

    print(f"\n[GUARDRAIL STOP] Reached max_steps={max_steps}.")

if __name__ == "__main__":
    run_bounded_agent("Investigate why BGP is down on edge-rtr-02 and check the uplink interface.")
