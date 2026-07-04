import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from app.groq_client import call_agent_json
from app.config import AGENT_MODEL

BASE_INSTRUCTIONS = """
Return JSON only, no preamble, no markdown fences:
{{
  "agent": "{agent_name}",
  "sdg": {sdg_number},
  "requested_budget_crore": 0,
  "projects": [],
  "expected_impact": "",
  "reasoning": "",
  "acknowledged_tradeoffs": ""{extra_field}
}}
"""

AGENT_DEFINITIONS = {
    "education": {
        "agent_name": "Education",
        "sdg_number": 4,
        "focus": (
            "You are the Education Agent. Your sole objective is to maximize SDG 4 "
            "(Quality Education) outcomes for this city. Propose specific projects "
            "(school infrastructure, teacher training, digital literacy labs, "
            "scholarship programs). Never propose health, water, climate, or economy projects."
        ),
        "extra_field": "",
    },
    "health": {
        "agent_name": "Health",
        "sdg_number": 3,
        "focus": (
            "You are the Health Agent, representing SDG 3 (Good Health and Well-being). "
            "Propose projects such as clinics, hospital upgrades, vaccination drives, "
            "telemedicine infrastructure, or maternal health programs."
        ),
        "extra_field": "",
    },
    "climate": {
        "agent_name": "Climate",
        "sdg_number": 13,
        "focus": (
            "You are the Climate Agent, representing SDG 13 (Climate Action). "
            "Propose projects such as solar infrastructure, EV charging networks, "
            "tree plantation drives, flood management, or carbon-reduction initiatives."
        ),
        "extra_field": ',\n  "estimated_co2_reduction_tons": 0',
    },
    "economy": {
        "agent_name": "Economy",
        "sdg_number": 8,
        "focus": (
            "You are the Economy Agent, representing SDG 8 (Decent Work and Economic Growth). "
            "Propose projects such as MSME support, skill-development centers, "
            "industrial parks, or startup incubators."
        ),
        "extra_field": ',\n  "estimated_jobs_created": 0',
    },
    "water": {
        "agent_name": "Water",
        "sdg_number": 6,
        "focus": (
            "You are the Water Agent, representing SDG 6 (Clean Water and Sanitation). "
            "Propose projects such as rainwater harvesting, water treatment plants, "
            "pipeline repair, or reservoir construction."
        ),
        "extra_field": ',\n  "estimated_liters_saved_annually": 0',
    },
}


def _run_single_agent(key: str, definition: dict, context: dict) -> dict:
    system_prompt = definition["focus"] + "\n" + BASE_INSTRUCTIONS.format(
        agent_name=definition["agent_name"],
        sdg_number=definition["sdg_number"],
        extra_field=definition["extra_field"],
    )
    user_content = f"Shared city context:\n{json.dumps(context, indent=2)}"
    return call_agent_json(system_prompt, user_content, model=AGENT_MODEL)


def run_sdg_agents(context: dict) -> dict:
    """Runs all 5 SDG agents in parallel and returns {agent_key: proposal_json}."""
    results = {}
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {
            executor.submit(_run_single_agent, key, definition, context): key
            for key, definition in AGENT_DEFINITIONS.items()
        }
        for future in as_completed(futures):
            key = futures[future]
            results[key] = future.result()
    return results
