import json
from app.groq_client import call_agent_json
from app.config import REASONING_MODEL

SYSTEM_PROMPT = """You are the Debate Coordinator. You have received 5 JSON proposals
from specialized SDG agents, all competing for the same fixed budget.

Analyze them and identify:
- Direct budget conflicts (combined requests exceed the total budget)
- Overlapping or redundant projects across agents
- Synergies (projects that would reinforce each other if funded together)
- The weakest argument and why
- The strongest argument and why

Be adversarial but fair - your job is to stress-test every proposal, not to
favor any one SDG.

Return JSON only, no preamble, no markdown fences:
{
  "total_requested": 0,
  "over_budget_by": 0,
  "conflicts": [],
  "synergies": [],
  "weakest_proposal": "",
  "strongest_proposal": "",
  "debate_summary": ""
}
"""


def run_debate(context: dict, proposals: dict) -> dict:
    user_content = (
        f"City context:\n{json.dumps(context, indent=2)}\n\n"
        f"Agent proposals:\n{json.dumps(proposals, indent=2)}"
    )
    return call_agent_json(SYSTEM_PROMPT, user_content, model=REASONING_MODEL)
