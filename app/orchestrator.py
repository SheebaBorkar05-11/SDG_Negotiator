from app.agents.context_builder import build_context
from app.agents.sdg_agents import run_sdg_agents
from app.agents.debate import run_debate
from app.agents.critic import run_critic
from app.agents.citizen import run_citizen_feedback
from app.agents.mediator import run_mediator
from app.agents.budget_auditor import audit_budget
from app.agents.report import generate_report
from app.config import MAX_BUDGET_REVISIONS


def run_negotiation(city: str, population: str, total_budget_crore: float, problems: list) -> dict:
    """
    Runs the full multi-agent pipeline:
    Context -> 5 SDG agents (parallel) -> Debate -> Critic -> Citizen feedback
    -> Mediator -> Budget audit (self-correcting loop) -> Report
    """
    context = build_context(city, population, total_budget_crore, problems)
    proposals = run_sdg_agents(context)
    debate = run_debate(context, proposals)
    critic = run_critic(proposals, debate)
    citizen_feedback = run_citizen_feedback(proposals, debate)

    mediator_output = run_mediator(context, proposals, debate, critic, citizen_feedback)
    audit = audit_budget(mediator_output, total_budget_crore)

    revisions = 0
    while not audit["is_valid"] and revisions < MAX_BUDGET_REVISIONS:
        correction_note = (
            f"Your allocations summed to {audit['total_allocated']} crore, "
            f"but the target is exactly {total_budget_crore} crore "
            f"(difference: {audit['difference']}). Recalculate so amounts sum exactly."
        )
        mediator_output = run_mediator(
            context, proposals, debate, critic, citizen_feedback, correction_note=correction_note
        )
        audit = audit_budget(mediator_output, total_budget_crore)
        revisions += 1

    report_markdown = generate_report(context, proposals, debate, citizen_feedback, mediator_output, audit)

    return {
        "context": context,
        "proposals": proposals,
        "debate": debate,
        "critic": critic,
        "citizen_feedback": citizen_feedback,
        "mediator_output": mediator_output,
        "budget_audit": audit,
        "revisions_needed": revisions,
        "report_markdown": report_markdown,
    }
