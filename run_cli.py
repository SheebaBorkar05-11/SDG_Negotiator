"""
Quick local test — run the whole negotiation from the terminal, no server needed.
Usage: python run_cli.py
"""
import json
from app.orchestrator import run_negotiation

if __name__ == "__main__":
    result = run_negotiation(
        city="Pune",
        population="3.5 lakh",
        total_budget_crore=10,
        problems=[
            "High air pollution",
            "Water shortage",
            "Low literacy",
            "Poor healthcare",
            "High unemployment",
        ],
    )

    print("\n===== FINAL BUDGET ALLOCATION =====")
    print(json.dumps(result["mediator_output"], indent=2))

    print("\n===== BUDGET AUDIT =====")
    print(json.dumps(result["budget_audit"], indent=2))

    print("\n===== FULL REPORT =====\n")
    print(result["report_markdown"])
