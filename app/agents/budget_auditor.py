def audit_budget(mediator_output: dict, target_budget: float) -> dict:
    """
    Sums the Mediator's allocations and checks they match the target budget.
    Deliberately done in plain Python rather than another LLM call - arithmetic
    checks should be exact, not probabilistic.
    """
    allocations = mediator_output.get("allocations", [])
    total = sum(a.get("amount_crore", 0) for a in allocations)
    difference = round(total - target_budget, 4)
    is_valid = abs(difference) < 0.01

    return {
        "total_allocated": total,
        "target_budget": target_budget,
        "difference": difference,
        "is_valid": is_valid,
    }
