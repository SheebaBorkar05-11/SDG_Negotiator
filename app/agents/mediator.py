import json
from app.groq_client import call_agent_json
from app.config import REASONING_MODEL

SYSTEM_PROMPT = """You are an independent City Planning Mediator. You do not favor any SDG.

You have access to all 5 agent proposals, the Debate Coordinator's analysis,
the Critic's flagged issues, and citizen feedback.

Allocate exactly the total budget across all 5 sectors.

Constraints:
- Every SDG must receive some funding (no zeros)
- The amounts MUST sum to exactly the total budget given - this is critical
- Prioritize highest-impact-per-rupee, not the loudest argument
- Avoid funding overlapping/duplicate projects identified in the debate
- Address at least one concern raised in citizen feedback

For each sector, explain WHY it received that amount and what was
deprioritized and why.

Return JSON only, no preamble, no markdown fences:
{
  "allocations": [
    {"sector": "", "amount_crore": 0, "funded_projects": [], "reasoning": ""}
  ],
  "total_allocated": 0,
  "tradeoffs_made": "",
  "risks": "",
  "future_recommendations": ""
}
"""


def run_mediator(context: dict, proposals: dict, debate: dict, critic: dict,
                  citizen_feedback: dict, correction_note: str = "") -> dict:
    user_content = (
        f"Total budget to allocate: {context.get('total_budget_crore')} crore\n\n"
        f"City context:\n{json.dumps(context, indent=2)}\n\n"
        f"Proposals:\n{json.dumps(proposals, indent=2)}\n\n"
        f"Debate:\n{json.dumps(debate, indent=2)}\n\n"
        f"Critic notes:\n{json.dumps(critic, indent=2)}\n\n"
        f"Citizen feedback:\n{json.dumps(citizen_feedback, indent=2)}"
    )
    if correction_note:
        user_content += f"\n\nIMPORTANT CORRECTION NEEDED: {correction_note}"
    return call_agent_json(SYSTEM_PROMPT, user_content, model=REASONING_MODEL)
