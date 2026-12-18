import json
import re
import sys
from pathlib import Path
from pydantic import BaseModel, ValidationError, field_validator

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat_history

class VlanConfig(BaseModel):
    vlan_id: int
    name: str

    @field_validator("vlan_id")
    @classmethod
    def check_vlan_range(cls, v: int) -> int:
        if not (2 <= v <= 4094):
            raise ValueError(f"vlan_id must be between 2 and 4094, got {v}")
        return v

def extract_validated_vlan(user_request: str, max_attempts: int = 3) -> VlanConfig:
    """Запрашивает JSON, валидирует через Pydantic и при ошибке просит модель исправиться (стр. 143)."""
    messages = [
        {
            "role": "system",
            "content": "Extract VLAN parameters. Respond with ONLY raw JSON: {\"vlan_id\": <int>, \"name\": <str>}. No markdown.",
        },
        {"role": "user", "content": user_request},
    ]

    for attempt in range(1, max_attempts + 1):
        raw = chat_history(messages, temperature=0.0, max_tokens=150)
        # Defensive parsing: убираем возможные markdown-обёртки ```json ... ```
        cleaned = re.sub(r"```(?:json)?|```", "", raw).strip()
        try:
            return VlanConfig.model_validate_json(cleaned)
        except (ValidationError, json.JSONDecodeError) as err:
            print(f"[Attempt {attempt} failed validation]: {err}")
            messages.append({"role": "assistant", "content": raw})
            messages.append({
                "role": "user",
                "content": f"Validation error: {err}. Fix the JSON and return ONLY valid JSON.",
            })

    raise RuntimeError("Failed to get valid structured output after retries")

if __name__ == "__main__":
    print("=== Тест 10.3: Structured Output + Validation Retry ===")
    # Передаём намеренно сложный запрос, чтобы проверить валидацию
    result = extract_validated_vlan("Create VLAN 150 named CORP_VOICE_USERS on core switch")
    print("Successfully validated object:", result.model_dump())
