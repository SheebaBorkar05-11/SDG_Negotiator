"""
Interactive chatbot-style CLI for the Multi-Agent SDG Budget Negotiator.
Asks the user questions one at a time, just like a chatbot conversation,
then runs the full multi-agent pipeline and prints the result.

Usage: python chat_cli.py
"""
import json
from app.orchestrator import run_negotiation


def ask(question: str) -> str:
    answer = input(f"\n🤖 {question}\n> ").strip()
    while not answer:
        answer = input("   (please enter something)\n> ").strip()
    return answer


def ask_budget(question: str) -> float:
    while True:
        raw = ask(question)
        try:
            return float(raw)
        except ValueError:
            print("   Please enter a number, e.g. 10")


def ask_problems() -> list:
    print("\n🤖 List the city's main problems, one at a time.")
    print("   Type 'done' when you're finished (enter at least 1).")
    problems = []
    while True:
        entry = input(f"> Problem {len(problems) + 1} (or 'done'): ").strip()
        if entry.lower() == "done":
            if problems:
                break
            print("   Add at least one problem before finishing.")
            continue
        if entry:
            problems.append(entry)
    return problems


def main():
    print("=" * 60)
    print(" 🌍 Multi-Agent SDG Budget Negotiator — Interactive Setup")
    print("=" * 60)
    print("Answer a few quick questions and the AI council will debate")
    print("and allocate your city's budget across 5 SDGs.")

    city = ask("What city is this budget for?")
    population = ask("What's the population? (e.g. '3.5 lakh' or '350000')")
    total_budget_crore = ask_budget("What's the total budget, in ₹ crore? (e.g. 10)")
    problems = ask_problems()

    print("\n🤖 Got it. Running the AI council now — this takes 10-30 seconds...\n")

    result = run_negotiation(
        city=city,
        population=population,
        total_budget_crore=total_budget_crore,
        problems=problems,
    )

    print("\n" + "=" * 60)
    print(" ✅ FINAL BUDGET ALLOCATION")
    print("=" * 60)
    print(json.dumps(result["mediator_output"], indent=2))

    print("\n" + "=" * 60)
    print(" 🔍 BUDGET AUDIT")
    print("=" * 60)
    print(json.dumps(result["budget_audit"], indent=2))

    print("\n" + "=" * 60)
    print(" 📄 FULL REPORT")
    print("=" * 60)
    print(result["report_markdown"])

    save = input("\n🤖 Save the full report to a file? (y/n): ").strip().lower()
    if save == "y":
        filename = f"{city.lower().replace(' ', '_')}_sdg_report.md"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(result["report_markdown"])
        print(f"   Saved to {filename}")


if __name__ == "__main__":
    main()
