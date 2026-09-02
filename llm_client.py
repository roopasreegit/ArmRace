"""
Shared Groq LLM client wrapper.

Reads GROQ_API_KEY from the environment — never hardcode a key in source.
If the key is missing, raises a clear error rather than failing silently
deep inside an agent call.
"""

import os
from groq import Groq

_client: Groq | None = None

MODEL = "openai/gpt-oss-120b"


def get_client() -> Groq:
    global _client
    if _client is None:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY not set. Get a free key at console.groq.com "
                "and run: export GROQ_API_KEY=your_key_here"
            )
        _client = Groq(api_key=api_key)
    return _client


def chat(system_prompt: str, user_prompt: str, max_tokens: int = 300, temperature: float = 0.7,
         reasoning_effort: str = "low") -> str:
    client = get_client()
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=max_tokens,
        temperature=temperature,
        reasoning_effort=reasoning_effort,
    )
    content = response.choices[0].message.content
    if not content or not content.strip():
        raise RuntimeError(
            f"Groq returned empty content (finish_reason={response.choices[0].finish_reason}). "
            f"Likely max_tokens too low for this model's reasoning overhead — try increasing it."
        )
    return content.strip()
