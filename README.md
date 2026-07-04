# Multi-Agent SDG Budget Negotiator (Python)

Five SDG-focused AI agents (Education, Health, Climate, Economy, Water) each
propose how to spend a fixed city budget. A Debate Coordinator, Critic, and
Citizen Feedback agent stress-test the proposals, and a Mediator Agent
produces the final allocation — with a self-correcting loop if the math
doesn't add up.

## Project Structure

```
sdg-negotiator/
├── app/
│   ├── main.py              # FastAPI app (POST /negotiate, GET /health)
│   ├── config.py             # env vars, model names
│   ├── groq_client.py        # Groq API wrapper (equivalent to groqClient.js)
│   ├── models.py             # Pydantic request schema
│   ├── orchestrator.py       # runs the full pipeline, handles budget revisions
│   └── agents/
│       ├── context_builder.py
│       ├── sdg_agents.py     # education/health/climate/economy/water (parallel)
│       ├── debate.py
│       ├── critic.py
│       ├── citizen.py
│       ├── mediator.py
│       ├── budget_auditor.py # plain Python arithmetic check, no LLM
│       └── report.py
├── run_cli.py                 # test the whole pipeline from the terminal
├── requirements.txt
├── Dockerfile
├── .env.example
└── .gitignore
```

## Required Software

- Python 3.11+ (3.10 will also work)
- pip
- A free Groq API key: https://console.groq.com/keys
- (Optional, for deployment) Docker — not needed to run locally
- (Optional, for deployment) Git + GitHub account, Render account

## Local Setup

```bash
cd sdg-negotiator
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# then edit .env and paste your real GROQ_API_KEY
```

## Run it

**Option A — quick terminal test (no server, no frontend needed):**
```bash
python run_cli.py
```
This runs the full negotiation for a sample city (Pune) and prints the
final allocation, budget audit, and full Markdown report.

**Option B — run as an API server:**
```bash
uvicorn app.main:app --reload
```
Then visit `http://127.0.0.1:8000/docs` — FastAPI auto-generates an
interactive Swagger UI where you can POST a request without writing any
frontend code at all. Example request body:
```json
{
  "city": "Pune",
  "population": "3.5 lakh",
  "total_budget_crore": 10,
  "problems": ["High air pollution", "Water shortage", "Low literacy", "Poor healthcare", "High unemployment"]
}
```

## How the pipeline works

1. **Context Builder** turns raw input into structured JSON
2. **5 SDG agents run in parallel** (ThreadPoolExecutor) — each proposes projects and a budget ask
3. **Debate Coordinator** finds conflicts, overlaps, synergies
4. **Critic** stress-tests weak arguments
5. **Citizen Feedback** simulates 5 stakeholder reactions
6. **Mediator** allocates the exact budget across all 5 sectors
7. **Budget Auditor** (plain Python, not an LLM call) checks the allocations sum correctly — if not, it's sent back to the Mediator with a correction note, up to `MAX_BUDGET_REVISIONS` times
8. **Report Generator** writes the final Markdown report

## Deploying to Render (Free Tier)

1. Push this project to a GitHub repo.
2. Render dashboard → New → **Web Service** → connect the repo.
3. Environment: **Docker** (Render will auto-detect the Dockerfile).
4. Instance type: **Free**.
5. Add environment variables (Render dashboard → Environment):

   | Key | Value |
   |---|---|
   | `GROQ_API_KEY` | your real key |
   | `AGENT_MODEL` | `llama-3.1-8b-instant` |
   | `REASONING_MODEL` | `llama-3.3-70b-versatile` |
   | `MAX_BUDGET_REVISIONS` | `2` |

6. Deploy. You'll get a URL like `https://sdg-negotiator.onrender.com`.
7. Test it: `https://sdg-negotiator.onrender.com/health` should return `{"status": "ok"}`.
8. Full docs UI at `https://sdg-negotiator.onrender.com/docs`.

### ⚠️ Free tier notes
- No persistent disk — this app has no database, so that's not an issue here (it's stateless per-request).
- The service **spins down after 15 minutes of inactivity** and takes 30-60s to wake up.

### Keeping it awake (cron job)
Use a free service like **cron-job.org** or **UptimeRobot**:
- Set it to `GET` your `/health` endpoint every 10 minutes.
- Do this the night before a demo, not minutes before — the first request after a cold start is slower (container boot + first LLM call).

## Notes on model choice
- The 5 SDG agents use the fast `llama-3.1-8b-instant` model since they run in parallel and don't need heavy reasoning for a first proposal.
- Debate, Critic, and Mediator use the larger `llama-3.3-70b-versatile` since they need to reason about trade-offs across multiple proposals at once.
- You can change either in `.env` without touching any code.
