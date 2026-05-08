from __future__ import annotations

import json

from .schemas import EvaluationScore, MLProblem, ReasoningTrace
from .utils import PROMPTS_DIR, read_text


def _problem_block(problem: MLProblem) -> str:
    payload = problem.model_dump()
    return json.dumps(payload, indent=2, ensure_ascii=False)


def render_generation_prompt(problem: MLProblem) -> str:
    template = read_text(PROMPTS_DIR / "trace_generation_prompt.md")
    return template.replace("{problem_json}", _problem_block(problem))


def render_evaluation_prompt(problem: MLProblem, trace: ReasoningTrace) -> str:
    template = read_text(PROMPTS_DIR / "trace_evaluation_prompt.md")
    return (
        template
        .replace("{problem_json}", _problem_block(problem))
        .replace("{trace_json}", json.dumps(trace.model_dump(), indent=2, ensure_ascii=False))
    )


def render_revision_prompt(
    problem: MLProblem,
    trace: ReasoningTrace,
    evaluation: EvaluationScore,
) -> str:
    template = read_text(PROMPTS_DIR / "trace_revision_prompt.md")
    return (
        template
        .replace("{problem_json}", _problem_block(problem))
        .replace("{trace_json}", json.dumps(trace.model_dump(), indent=2, ensure_ascii=False))
        .replace("{evaluation_json}", json.dumps(evaluation.model_dump(), indent=2, ensure_ascii=False))
    )
