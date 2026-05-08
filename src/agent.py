from __future__ import annotations

from .llm_client import LLMResponse, call_llm
from .prompts import render_evaluation_prompt, render_generation_prompt, render_revision_prompt
from .schemas import (
    AgentRunConfig,
    EvaluationReport,
    EvaluationScore,
    MLProblem,
    ReasoningTrace,
    RevisionResult,
    RUBRIC_DIMENSIONS,
)
from .utils import extract_json_object


SYSTEM_PROMPT = """You are a senior machine learning engineer and strict AI reasoning-data reviewer.
Return only valid JSON that matches the requested schema. Do not include markdown fences.
Use concise, reviewable reasoning sections; do not include private hidden chain-of-thought.
"""

STRICT_REVIEW_RETRY_NOTE = """

Additional strict-review instruction:
Your evaluation appears too permissive or lacks actionable critique. Re-evaluate as a strict senior reviewer.
Do not give a perfect score unless the trace is unusually complete, specific, measurable, and deployment-aware.
Identify concrete improvement opportunities whenever possible.
"""

FORCE_MEANINGFUL_REVISION_NOTE = """

Additional revision instruction:
The revised trace must be meaningfully different from the original. Add concrete improvements such as
clearer diagnostic ordering, measurable acceptance criteria, deployment monitoring, fallback workflow,
trade-offs, or risk controls. Do not return an identical trace.
"""


def generate_trace(problem: MLProblem, config: AgentRunConfig) -> tuple[ReasoningTrace, LLMResponse]:
    response = call_llm(
        provider=config.provider,
        model=config.model,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=render_generation_prompt(problem),
        temperature=config.temperature,
    )
    payload = extract_json_object(response.text)
    return ReasoningTrace(**payload), response


def _clean_feedback(items: object) -> list[str]:
    if not isinstance(items, list):
        return []

    cleaned: list[str] = []
    for item in items:
        text = str(item).strip()
        if not text:
            continue
        if text.lower() in {
            "none",
            "none reported",
            "n/a",
            "na",
            "no significant weaknesses identified",
        }:
            continue
        cleaned.append(text)

    return cleaned


def _finalize_evaluation_payload(payload: dict) -> dict:
    scores = payload.get("scores") or {}

    normalized_scores = {
        dim: int(scores.get(dim, 1))
        for dim in RUBRIC_DIMENSIONS
    }

    for dim, value in normalized_scores.items():
        normalized_scores[dim] = max(1, min(5, value))

    total = sum(normalized_scores.values())

    payload["scores"] = normalized_scores
    payload["total_score"] = total
    payload["normalized_score"] = round(total / 30, 3)
    payload["strengths"] = _clean_feedback(payload.get("strengths"))
    payload["weaknesses"] = _clean_feedback(payload.get("weaknesses"))
    payload["missing_or_uncertain_points"] = _clean_feedback(
        payload.get("missing_or_uncertain_points")
    )
    payload["improvement_suggestions"] = _clean_feedback(
        payload.get("improvement_suggestions")
    )

    return payload


def _looks_too_permissive(payload: dict) -> bool:
    payload = _finalize_evaluation_payload(dict(payload))

    has_critique = bool(
        payload["weaknesses"]
        or payload["missing_or_uncertain_points"]
        or payload["improvement_suggestions"]
    )

    return payload["total_score"] >= 29 and not has_critique


def evaluate_trace(
    problem: MLProblem,
    trace: ReasoningTrace,
    config: AgentRunConfig,
) -> tuple[EvaluationScore, LLMResponse]:
    
    prompt = render_evaluation_prompt(problem, trace)

    response = call_llm(
        provider=config.provider,
        model=config.model,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=prompt,
        temperature=0.0,
    )
    payload = extract_json_object(response.text)

    if _looks_too_permissive(payload):
        response = call_llm(
            provider=config.provider,
            model=config.model,
            system_prompt=SYSTEM_PROMPT,
            user_prompt=prompt + STRICT_REVIEW_RETRY_NOTE,
            temperature=0.0,
        )
        payload = extract_json_object(response.text)

    payload = _finalize_evaluation_payload(payload)
    return EvaluationScore(**payload), response


def _same_trace(left: ReasoningTrace, right: ReasoningTrace) -> bool:
    return left.model_dump() == right.model_dump()


def revise_trace(
    problem: MLProblem,
    trace: ReasoningTrace,
    evaluation: EvaluationScore,
    config: AgentRunConfig,
) -> tuple[RevisionResult, LLMResponse]:
    
    prompt = render_revision_prompt(problem, trace, evaluation)

    response = call_llm(
        provider=config.provider,
        model=config.model,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=prompt,
        temperature=config.temperature,
    )
    payload = extract_json_object(response.text)
    revision = RevisionResult(**payload)

    if _same_trace(trace, revision.revised_trace):
        response = call_llm(
            provider=config.provider,
            model=config.model,
            system_prompt=SYSTEM_PROMPT,
            user_prompt=prompt + FORCE_MEANINGFUL_REVISION_NOTE,
            temperature=config.temperature,
        )
        payload = extract_json_object(response.text)
        revision = RevisionResult(**payload)

    return revision, response


def run_agent(problem: MLProblem, config: AgentRunConfig) -> EvaluationReport:
    original_trace, gen_response = generate_trace(problem, config)
    provider = gen_response.provider
    model = gen_response.model

    original_eval, _ = evaluate_trace(problem, original_trace, config)
    revision, _ = revise_trace(problem, original_trace, original_eval, config)
    revised_eval, _ = evaluate_trace(problem, revision.revised_trace, config)

    return EvaluationReport(
        problem=problem,
        provider=provider,
        model=model,
        original_trace=original_trace,
        original_evaluation=original_eval,
        revised_trace=revision.revised_trace,
        revised_evaluation=revised_eval,
        revision_summary=revision.revision_summary,
    )
