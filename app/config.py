import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

if not GROQ_API_KEY:
    # Don't crash on import (useful for tests), but warn loudly.
    print("[WARNING] GROQ_API_KEY is not set. Set it in your .env file or environment.")

# Fast, cheap model for the 5 SDG agents (they run in parallel, so speed matters)
AGENT_MODEL = os.getenv("AGENT_MODEL", "llama-3.1-8b-instant")

# Stronger model for reasoning-heavy stages (debate, mediation, final report)
REASONING_MODEL = os.getenv("REASONING_MODEL", "llama-3.3-70b-versatile")

# Max number of Mediator revision rounds if the budget doesn't add up
MAX_BUDGET_REVISIONS = int(os.getenv("MAX_BUDGET_REVISIONS", "2"))
