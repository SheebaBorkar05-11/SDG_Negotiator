import json
from app.groq_client import call_agent_json
from app.config import AGENT_MODEL

SYSTEM_PROMPT = """You are simulating public reaction to a proposed city budget split.

Roleplay brief reactions (2-3 sentences each) from these stakeholder groups,
based on the proposals and debate so far:
- A parent of school-age children
- A small business owner
- An environmental activist
- A daily-wage worker
- An elderly resident concerned about healthcare access

Each reaction should reflect realistic priorities and concerns, not generic praise.

Return JSON only, no preamble, no markdown fences:
{
  "citizen_reactions": [
    {"persona": "", "reaction": ""}
  ],
  "public_sentiment_summary": ""
}
"""


def run_citizen_feedback(proposals: dict, debate: dict) -> dict:
    user_content = (
        f"Proposals:\n{json.dumps(proposals, indent=2)}\n\n"
        f"Debate summary:\n{json.dumps(debate, indent=2)}"
    )
    return call_agent_json(SYSTEM_PROMPT, user_content, model=AGENT_MODEL)
