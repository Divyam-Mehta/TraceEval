from src.schemas import EvaluationScore, MLProblem, ReasoningTrace


def test_problem_schema_accepts_real_prompt():
    problem = MLProblem(
        title="Production defect detector misses scratches",
        prompt="A defect detector works on validation images but misses scratches in production.",
        domain="computer_vision",
    )
    assert problem.domain == "computer_vision"
    assert "scratches" in problem.prompt


def test_reasoning_trace_markdown():
    trace = ReasoningTrace(
        problem_understanding="The validation and production behavior differ.",
        assumptions=["Inputs are from the same product family."],
        step_by_step_reasoning=["Compare validation and production distributions."],
        checks_to_perform=["Inspect lighting and camera exposure."],
        decision_points=["If lighting differs, fix imaging first."],
        likely_root_causes=["Specular reflections hide fine scratches."],
        recommended_actions=["Capture production examples and recalibrate thresholds."],
        final_answer="Start by validating the imaging setup before retraining.",
    )
    md = trace.as_markdown()
    assert "Problem Understanding" in md
    assert "Specular reflections" in md


def test_evaluation_score_validates_rubric():
    score = EvaluationScore(
        scores={
            "technical_correctness": 4,
            "logical_consistency": 4,
            "completeness": 3,
            "clarity": 5,
            "actionability": 4,
            "domain_awareness": 4,
        },
        total_score=24,
        normalized_score=0.8,
        strengths=["Clear"],
        weaknesses=["Could be more complete"],
        missing_or_uncertain_points=["Needs more production context"],
        improvement_suggestions=["Add diagnostic ordering"],
        evaluator_summary="Good trace overall.",
    )
    assert score.total_score == 24
