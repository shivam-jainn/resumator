import json
from typing import Any

from openai import OpenAI

from constants import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL


client = OpenAI(base_url=OPENAI_BASE_URL, api_key=OPENAI_API_KEY)


def _strip_code_fences(content: str) -> str:
    content = content.strip()
    if "```json" in content:
        content = content.replace("```json", "")
    if "```" in content:
        content = content.replace("```", "")
    return content.strip()


def chat_json(system_prompt: str, user_prompt: str, max_tokens: int = 800) -> Any:
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        temperature=0,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    content = response.choices[0].message.content or ""
    return json.loads(_strip_code_fences(content))
