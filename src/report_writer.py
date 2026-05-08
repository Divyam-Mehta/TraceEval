from __future__ import annotations

from pathlib import Path

from .schemas import EvaluationReport, EvaluationScore
from .utils import RESULTS_DIR, write_json


def _score_table(score: EvaluationScore) -> str:
    rows = ["| Dimension | Score |", "|---|---:|"]
    for dim, value in score.scores.items():
        rows.append(f"| `{dim}` | {value}/5 |")
    rows.append(f"| **Total** | **{score.total_score}/30** |")
    rows.append(f"| **Normalized** | **{score.normalized_score:.2f}** |")
    return "\n".join(rows)


def _bullet_list(items: list[str]) -> str:
    if not items:
        return "- None reported."
    return "\n".join(f"- {item}" for item in items)


def render_markdown(report: EvaluationReport) -> str:
    """Render a full report in Markdown."""
    return f"""# TraceEval-ML LLM Agent Report

## Problem

**Title:** {report.problem.title}  
**Domain:** {report.problem.domain}  
**Provider / Model:** {report.provider} / `{report.model}`

### Prompt

{report.problem.prompt}

### Additional Context

{report.problem.context or "No additional context provided."}

---

## Original Reasoning Trace

{report.original_trace.as_markdown()}

---

## Original Evaluation

{_score_table(report.original_evaluation)}

### Strengths
{_bullet_list(report.original_evaluation.strengths)}

### Weaknesses
{_bullet_list(report.original_evaluation.weaknesses)}

### Missing or Uncertain Points
{_bullet_list(report.original_evaluation.missing_or_uncertain_points)}

### Improvement Suggestions
{_bullet_list(report.original_evaluation.improvement_suggestions)}

### Evaluator Summary

{report.original_evaluation.evaluator_summary}

---

## Revised Reasoning Trace

{report.revised_trace.as_markdown()}

---

## Revised Evaluation

{_score_table(report.revised_evaluation)}

### Strengths
{_bullet_list(report.revised_evaluation.strengths)}

### Remaining Weaknesses
{_bullet_list(report.revised_evaluation.weaknesses)}

### Revision Summary

{report.revision_summary}

---

## Score Delta

Normalized score changed from **{report.original_evaluation.normalized_score:.2f}** to **{report.revised_evaluation.normalized_score:.2f}**.

**Delta:** {report.score_delta():+.2f}
"""


def write_json_report(report: EvaluationReport, path: Path | None = None) -> Path:
    path = path or RESULTS_DIR / "llm_agent_report.json"
    return write_json(path, report.model_dump())


def write_markdown_report(report: EvaluationReport, path: Path | None = None) -> Path:
    path = path or RESULTS_DIR / "llm_agent_report.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_markdown(report), encoding="utf-8")
    return path
