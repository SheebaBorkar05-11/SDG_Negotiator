import json
from app.groq_client import call_agent
from app.config import REASONING_MODEL

SYSTEM_PROMPT = """You are a professional report writer for city planning documents.

Using all the data gathered (context, proposals, debate, citizen feedback,
final allocation), produce a polished Markdown report with these sections:

# Executive Summary
# City Context
# Budget Allocation Table
# SDG Impact Breakdown (per sector)
# Citizen Sentiment Summary
# Key Trade-offs and Risks
# Timeline (phase the spending over 12-24 months)
# Future Recommendations

Keep it concise, evidence-based, and free of filler language.
Output Markdown only, no preamble, no code fences.
"""


def generate_report(context: dict, proposals: dict, debate: dict, citizen_feedback: dict,
                     mediator_output: dict, audit: dict) -> str:
    user_content = (
        f"City context:\n{json.dumps(context, indent=2)}\n\n"
        f"Proposals:\n{json.dumps(proposals, indent=2)}\n\n"
        f"Debate:\n{json.dumps(debate, indent=2)}\n\n"
        f"Citizen feedback:\n{json.dumps(citizen_feedback, indent=2)}\n\n"
        f"Final allocation:\n{json.dumps(mediator_output, indent=2)}\n\n"
        f"Budget audit:\n{json.dumps(audit, indent=2)}"
    )
    return call_agent(SYSTEM_PROMPT, user_content, model=REASONING_MODEL, temperature=0.5)
