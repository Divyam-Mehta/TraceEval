from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


RUBRIC_DIMENSIONS = (
    "technical_correctness",
    "logical_consistency",
    "completeness",
    "clarity",
    "actionability",
    "domain_awareness",
)


class MLProblem(BaseModel):

    title: str = Field(default="Untitled ML problem", min_length=1)
    prompt: str = Field(..., min_length=10)
    domain: str = Field(default="machine_learning")
    context: str = Field(default="")
    constraints: List[str] = Field(default_factory=list)


class ReasoningTrace(BaseModel):

    problem_understanding: str
    assumptions: List[str]
    step_by_step_reasoning: List[str]
    checks_to_perform: List[str]
    decision_points: List[str]
    likely_root_causes: List[str]
    recommended_actions: List[str]
    final_answer: str

    def as_markdown(self) -> str:
        sections = [
            ("Problem Understanding", self.problem_understanding),
            ("Assumptions", self.assumptions),
            ("Step-by-Step Reasoning", self.step_by_step_reasoning),
            ("Checks to Perform", self.checks_to_perform),
            ("Decision Points", self.decision_points),
            ("Likely Root Causes", self.likely_root_causes),
            ("Recommended Actions", self.recommended_actions),
            ("Final Answer", self.final_answer),
        ]
        chunks: List[str] = []
        for title, value in sections:
            chunks.append(f"### {title}")
            if isinstance(value, list):
                chunks.extend(f"- {item}" for item in value)
            else:
                chunks.append(value)
            chunks.append("")
        return "\n".join(chunks).strip()


class EvaluationScore(BaseModel):

    scores: Dict[str, int]
    total_score: int
    normalized_score: float
    strengths: List[str]
    weaknesses: List[str]
    missing_or_uncertain_points: List[str]
    improvement_suggestions: List[str]
    evaluator_summary: str

    @field_validator("scores")
    @classmethod
    def _scores_valid(cls, value: Dict[str, int]) -> Dict[str, int]:
        for dim in RUBRIC_DIMENSIONS:
            if dim not in value:
                raise ValueError(f"missing rubric dimension: {dim}")
            if not 1 <= value[dim] <= 5:
                raise ValueError(f"score for {dim} must be in range 1..5")
        return value

    @field_validator("normalized_score")
    @classmethod
    def _normalized_valid(cls, value: float) -> float:
        if not 0.0 <= value <= 1.0:
            raise ValueError("normalized_score must be between 0 and 1")
        return value


class RevisionResult(BaseModel):

    revised_trace: ReasoningTrace
    addressed_points: List[str]
    revision_summary: str


class AgentRunConfig(BaseModel):

    provider: str = "auto"
    model: Optional[str] = None
    temperature: float = 0.2

    @field_validator("provider")
    @classmethod
    def _provider_valid(cls, value: str) -> str:
        allowed = {"auto", "openai", "anthropic", "gemini"}
        value = value.lower().strip()
        if value not in allowed:
            raise ValueError(f"provider must be one of {sorted(allowed)}")
        return value


class EvaluationReport(BaseModel):

    problem: MLProblem
    provider: str
    model: str
    original_trace: ReasoningTrace
    original_evaluation: EvaluationScore
    revised_trace: ReasoningTrace
    revised_evaluation: EvaluationScore
    revision_summary: str

    def score_delta(self) -> float:
        return round(
            self.revised_evaluation.normalized_score
            - self.original_evaluation.normalized_score,
            3,
        )
