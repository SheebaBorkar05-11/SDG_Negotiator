"""
Thin wrapper around the Groq API, mirroring the shared groqClient.js
pattern from your Study Buddy project: one place all agents call through,
so swapping models or providers later only means editing this file.
"""

import json
import re
from groq import Groq
from app.config import GROQ_API_KEY, AGENT_MODEL

_client = Groq(api_key=GROQ_API_KEY)


def call_agent(system_prompt: str, user_content: str, model: str = AGENT_MODEL, temperature: float = 0.4) -> str:
    """Calls Groq's chat completion endpoint and returns raw text content."""
    response = _client.chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
    )
    return response.choices[0].message.content


def call_agent_json(system_prompt: str, user_content: str, model: str = AGENT_MODEL, temperature: float = 0.4) -> dict:
    """
    Calls the agent and parses its response as JSON. Handles the common case
    where the model wraps JSON in ```json ... ``` fences despite instructions.
    Falls back to returning {"raw_text": ...} if parsing fails, so a single
    bad response never crashes the whole pipeline.
    """
    raw = call_agent(system_prompt, user_content, model=model, temperature=temperature)
    cleaned = re.sub(r"^```(json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {"raw_text": raw, "parse_error": True}
