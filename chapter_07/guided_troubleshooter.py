import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat_history

SYSTEM_PROMPT = (
    "You are a senior Cisco IOS troubleshooting co-pilot.\n"
    "Rules:\n"
    "1. Give the 1-2 most likely causes based ONLY on provided evidence.\n"
    "2. Suggest ONE exact Cisco IOS 'show' command to run next.\n"
    "3. Do not invent device outputs."
)

class TroubleshooterSession:
    def __init__(self):
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

    def step(self, user_input: str) -> str:
        self.history.append({"role": "user", "content": user_input})
        reply = chat_history(self.history, temperature=0.0)
        self.history.append({"role": "assistant", "content": reply})
        return reply

if __name__ == "__main__":
    bot = TroubleshooterSession()

    print("=== Шаг 1: Симптом от инженера ===")
    step1 = bot.step("OSPF neighbor 10.0.0.2 on GigabitEthernet0/1 is stuck in EXSTART state. Where do I start?")
    print(step1)

    print("\n=== Шаг 2: Инженер передаёт реальный вывод MTU с обеих сторон ===")
    evidence = (
        "Output from R1 (show interfaces Gi0/1 | include MTU): MTU 1500 bytes\n"
        "Output from R2 (show interfaces Gi0/1 | include MTU): MTU 9000 bytes\n"
        "What is the root cause and how to fix it in Cisco IOS?"
    )
    step2 = bot.step(evidence)
    print(step2)
