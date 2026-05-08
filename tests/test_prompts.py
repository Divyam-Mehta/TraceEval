from src.prompts import render_generation_prompt
from src.schemas import MLProblem


def test_generation_prompt_contains_user_problem():
    problem = MLProblem(
        title="RL instability",
        prompt="A PPO agent trains well but collapses during deterministic evaluation.",
        domain="reinforcement_learning",
    )
    prompt = render_generation_prompt(problem)
    assert "PPO agent" in prompt
    assert "Do not invent" in prompt
