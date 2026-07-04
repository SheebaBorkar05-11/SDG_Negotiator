import json
from app.groq_client import call_agent_json
from app.config import REASONING_MODEL

SYSTEM_PROMPT = """You are the Critic Agent. Review the Debate Coordinator's summary
and the original 5 proposals.

Find flaws the Debate Coordinator may have missed:
- Unrealistic cost estimates
- Vague or unverifiable impact claims
- Proposals ignoring the city's stated population/problems

Suggest concrete improvements for each proposal.

Return JSON only, no preamble, no markdown fences:
{
  "flagged_issues": [],
  "suggested_revisions": []
}
"""


def run_critic(proposals: dict, debate: dict) -> dict:
    user_content = (
        f"Proposals:\n{json.dumps(proposals, indent=2)}\n\n"
        f"Debate summary:\n{json.dumps(debate, indent=2)}"
    )
    return call_agent_json(SYSTEM_PROMPT, user_content, model=REASONING_MODEL)
