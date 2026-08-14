# Multi-Agent Coding Assistant

Turns one natural-language sentence into a complete, runnable software
project, using three cooperating LLM agents orchestrated with LangGraph.

```
"Build a calculator web app with add, subtract, multiply and divide buttons."
        │
        ▼
   Planner Agent   → structured project plan (features, tech needs)
        │
        ▼
   Architect Agent → file tree + per-file purpose + dependencies
        │
        ▼
   Coder Agent     → real source code for every file, in dependency order
        │
        ▼
   File Generator  → writes files to disk, zips the project
        │
        ▼
   Evaluator       → scores the result against a weighted matrix
        │
        ▼
   Streamlit UI    → preview + download
```

## Setup (macOS, VS Code)

```bash
# 1. Clone / open the project folder in VS Code
cd multi_agent_coding_assistants

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your Groq API key
cp .env.example .env
# then edit .env and paste your key (get one free at console.groq.com)

# 5. Run the app
streamlit run app.py
```

VS Code tip: select the `.venv` interpreter (Cmd+Shift+P → "Python: Select
Interpreter") so linting and debugging use the same environment as the
terminal.

## Project layout

```
multi_agent_coding_assistant/
├── app.py                  # Streamlit UI — streams pipeline progress
├── requirements.txt
├── .env.example
├── agents/
│   ├── planner.py          # Agent 1 — requirement -> structured plan
│   ├── architect.py        # Agent 2 — plan -> file tree + dependencies
│   └── coder.py             # Agent 3 — file tree -> real source code
├── workflows/
│   └── graph.py             # LangGraph orchestrator (wires agents together)
├── utils/
│   ├── llm_client.py        # Groq call + JSON-to-Pydantic parsing/retries
│   ├── file_generator.py    # Writes generated files to disk + zips them
│   └── evaluator.py         # The weighted Evaluation Matrix
└── generated_projects/      # Output lands here, one sub-folder per run
```

## The Evaluation Matrix

Every generated project is automatically scored, the same way a reviewer
would grade a submission — a weighted rubric, not a pass/fail flag:

| Criterion            | Weight | Checks                                            |
|-----------------------|--------|----------------------------------------------------|
| Completeness           | 30%    | Every file the Architect planned was actually written |
| Syntax Validity         | 30%    | Every `.py` file parses with Python's `ast` module   |
| Structure Adherence     | 20%    | Planned folders exist on disk                        |
| Documentation           | 20%    | A real `README.md` (40+ words) was generated          |

This runs automatically after every generation and appears in the
"Evaluation Matrix" tab in the UI.

## Notes

- Model: any Groq-hosted model works; the spec recommends Kimi K2 or
  Qwen 3 (see `.env.example`).
- Framework: LangGraph, chosen over CrewAI for explicit state control
  and conditional error-stopping between agents.
- Error handling: if any agent fails (e.g. malformed LLM JSON after
  retries), the graph stops early and the UI surfaces the exact error
  instead of continuing on broken state.
