from app.groq_client import call_agent_json
from app.config import AGENT_MODEL

SYSTEM_PROMPT = """You are the Context Builder for a city budget planning system.

Given raw user input about a city, build a clean structured JSON that all
downstream agents will use as shared context.

Return JSON only, no preamble, no markdown fences:
{
  "city": "",
  "population": "",
  "total_budget_crore": 0,
  "problems": [],
  "priorities_mentioned_by_user": []
}
"""


def build_context(city: str, population: str, total_budget_crore: float, problems: list) -> dict:
    user_content = (
        f"City: {city}\n"
        f"Population: {population}\n"
        f"Total budget: {total_budget_crore} crore INR\n"
        f"Problems: {', '.join(problems)}"
    )
    result = call_agent_json(SYSTEM_PROMPT, user_content, model=AGENT_MODEL)
    # Always trust the numeric budget the user actually gave us, regardless
    # of what the model echoes back.
    result["total_budget_crore"] = total_budget_crore
    return result
