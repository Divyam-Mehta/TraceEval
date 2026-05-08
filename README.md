# TraceEval: Live LLM Agent for ML Reasoning Review

TraceEval is a Python + Streamlit UI project that runs a **live LLM agent** for machine-learning reasoning tasks.

You enter a real ML/AI engineering problem and the configured LLM performs the full agent workflow:

```text
Real user problem
    ↓
LLM generates a structured reasoning trace
    ↓
LLM evaluates the trace using a 6-dimension rubric
    ↓
LLM revises the trace based on feedback
    ↓
LLM re-evaluates the revised trace
    ↓
JSON + Markdown report
```

---

## Features

- Live LLM agent pipeline: generate → evaluate → revise → re-evaluate
- Streamlit app for entering real ML problems
- CLI interface for terminal use
- Provider support for OpenAI, Anthropic and Gemini
- Pydantic validation for every structured output
- Markdown and JSON report export
- Prompt templates separated under `prompts/`

---

## Repository structure

```text
traceeval-ml/
├── app.py
├── requirements.txt
├── .env.example
├── README.md
├── docs/
│   ├── example_usage.md
│   ├── project_overview.md
│   └── rubric_design.md
├── prompts/
│   ├── trace_generation_prompt.md
│   ├── trace_evaluation_prompt.md
│   └── trace_revision_prompt.md
├── scripts/
│   ├── run_agent.py
│   ├── generate_trace.py
│   ├── evaluate_trace.py
│   ├── revise_trace.py
│   └── run_demo.py
├── src/
│   ├── agent.py
│   ├── llm_client.py
│   ├── prompts.py
│   ├── report_writer.py
│   ├── schemas.py
│   └── utils.py
├── results/
│   └── .gitkeep
└── tests/
    ├── test_prompts.py
    ├── test_schemas.py
    └── test_utils.py
```

---

## Installation

Requires Python 3.10+.

```bash
git clone https://github.com/Divyam-Mehta/traceEval.git
cd traceEval

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
```

---

## Configure an LLM provider

Copy the environment file:

```bash
cp .env.example .env
```

Then add one API key:

```bash
OPENAI_API_KEY=your_key_here
# or
ANTHROPIC_API_KEY=your_key_here
# or
GEMINI_API_KEY=your_key_here
```

You can set:

```bash
TRACEEVAL_PROVIDER=openai
TRACEEVAL_MODEL=gpt-4o-mini
```

If `TRACEEVAL_PROVIDER=auto`, the code chooses the first configured provider key it finds.

---

## Run the Streamlit app

```bash
streamlit run app.py
```

Then enter a real problem, for example:

```text
A defect detection model performs well on validation images but misses scratches on reflective sheet-metal parts in production. Diagnose likely causes and propose next steps.
```

The app shows:

1. Original generated reasoning trace
2. LLM rubric evaluation
3. Revised reasoning trace
4. Revised evaluation
5. Downloadable Markdown report

---

## Run from CLI

```bash
python scripts/run_agent.py \
  --provider openai \
  --title "Reflective sheet-metal defect detection failure" \
  --domain computer_vision \
  --prompt "A defect detection model performs well on validation images but misses scratches on reflective sheet-metal parts in production. Diagnose likely causes and propose next steps." \
  --print-markdown
```

Reports are written to:

```text
results/llm_agent_report.json
results/llm_agent_report.md
```

---

## Rubric

The LLM reviewer scores the trace on six dimensions:

| Dimension | What it measures |
|---|---|
| `technical_correctness` | Whether the technical claims are plausible and correct |
| `logical_consistency` | Whether the reasoning steps follow each other |
| `completeness` | Whether the important aspects of the real problem are covered |
| `clarity` | Whether the trace is structured and readable |
| `actionability` | Whether the checks and actions are concrete |
| `domain_awareness` | Whether domain-specific reasoning is present |

---

## Notes

This project does not expose or request private hidden chain-of-thought. It asks the model for a concise, structured, reviewable reasoning trace with explicit sections such as assumptions, checks, decision points, root causes, and recommended actions.

---

## Future improvements

- Add LangGraph-style orchestration
- Add multi-agent critic/reviser mode
- Add batch mode over a user-supplied CSV of real tasks
- Add provider-specific structured-output schemas
- Add optional human review fields for annotation workflows
