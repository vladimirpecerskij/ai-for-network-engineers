import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

R1_LOGS = """Mar 18 02:14:07 R1 %LINK-3-UPDOWN: Interface GigabitEthernet0/2, changed state to down
Mar 18 02:14:09 R1 %OSPF-5-ADJCHG: Process 1, Nbr 10.0.0.6 on GigabitEthernet0/2 from FULL to DOWN"""

R2_LOGS = """Mar 18 02:14:10 R2 %OSPF-5-ADJCHG: Process 1, Nbr 10.0.0.5 on GigabitEthernet0/1 from FULL to DOWN
Mar 18 02:14:12 R2 %BGP-5-NBRCHANGE: neighbor 10.0.0.5 Down Interface flap"""

if __name__ == "__main__":
    prompt = (
        "You are a Cisco incident analyst. Below are time-correlated logs from R1 and R2.\n"
        "Propose the MOST LIKELY causal chain (earliest root cause first) as a numbered list.\n"
        "Label it as a hypothesis and list 2 Cisco IOS 'show' commands to confirm it.\n"
        "Use ONLY the events shown.\n\n"
        f"=== R1 ===\n{R1_LOGS}\n\n=== R2 ===\n{R2_LOGS}"
    )
    print(chat(prompt, temperature=0.0))
