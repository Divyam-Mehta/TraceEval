"""Streamlit UI for the live TraceEval-ML LLM agent.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import streamlit as st
from dotenv import load_dotenv

from src.agent import run_agent
from src.llm_client import LLMConfigurationError
from src.report_writer import render_markdown
from src.schemas import AgentRunConfig, MLProblem

load_dotenv()

st.set_page_config(page_title="TraceEval-ML LLM Agent", page_icon="🧠", layout="wide")

st.title("🧠 TraceEval-ML: Live LLM Agent")
st.markdown(
    """
Enter your own real ML/AI engineering problem, choose an LLM provider, and run the
agent live:
generate → evaluate → revise → re-evaluate.
"""
)

with st.sidebar:
    st.header("LLM Settings")
    provider = st.selectbox("Provider", options=["auto", "openai", "anthropic", "gemini"])
    model = st.text_input("Model override", placeholder="Leave blank to use .env/default")
    temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.2, step=0.1)
    st.caption("Set your API key in `.env` or your shell environment.")

st.header("1. Enter a real problem")
col_a, col_b = st.columns([2, 1])
with col_a:
    title = st.text_input("Problem title", value="Diagnose ML model failure")
    prompt = st.text_area(
        "Problem statement",
        height=180,
    )
with col_b:
    domain = st.text_input("Domain", value="machine_learning")
    context = st.text_area(
        "Optional context",
        height=180,
        placeholder="Add details about dataset, model, metrics, deployment setting, constraints, etc.",
    )

constraints_text = st.text_area(
    "Optional constraints, one per line",
    placeholder="No synthetic data\nPrefer practical diagnostic steps\nKeep recommendations concise",
)
constraints = [line.strip() for line in constraints_text.splitlines() if line.strip()]

run = st.button("Run LLM Agent", type="primary")

if run:
    if not prompt.strip():
        st.error("Please enter a problem statement.")
        st.stop()

    problem = MLProblem(
        title=title.strip() or "Untitled ML problem",
        prompt=prompt.strip(),
        domain=domain.strip() or "machine_learning",
        context=context.strip(),
        constraints=constraints,
    )
    config = AgentRunConfig(
        provider=provider,
        model=model.strip() or None,
        temperature=temperature,
    )

    with st.spinner("Running live LLM agent..."):
        try:
            report = run_agent(problem, config)
        except LLMConfigurationError as exc:
            st.error(str(exc))
            st.info("Copy `.env.example` to `.env`, add an API key, then restart Streamlit.")
            st.stop()
        except Exception as exc:  # noqa: BLE001 - show readable error in UI
            st.error(f"Agent run failed: {exc}")
            st.stop()

    st.success(f"Completed using {report.provider} / {report.model}")

    st.header("2. Original reasoning trace")
    st.markdown(report.original_trace.as_markdown())

    st.header("3. Original evaluation")
    st.json(report.original_evaluation.model_dump())

    st.header("4. Revised reasoning trace")
    st.markdown(report.revised_trace.as_markdown())

    st.header("5. Revised evaluation")
    st.json(report.revised_evaluation.model_dump())
    st.metric("Normalized score delta", f"{report.score_delta():+.2f}")

    st.header("6. Export report")
    md = render_markdown(report)
    st.download_button(
        "Download Markdown report",
        data=md,
        file_name="traceeval_llm_agent_report.md",
        mime="text/markdown",
    )
    with st.expander("Preview Markdown report"):
        st.markdown(md)
