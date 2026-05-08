from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

from src.agent import evaluate_trace, revise_trace
from src.llm_client import LLMConfigurationError
from src.schemas import AgentRunConfig, MLProblem, ReasoningTrace

load_dotenv()


def main() -> int:
    parser = argparse.ArgumentParser(description="Revise a trace with the live LLM agent.")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--title", default="Untitled ML problem")
    parser.add_argument("--domain", default="machine_learning")
    parser.add_argument("--provider", choices=["auto", "openai", "anthropic", "gemini"], default="auto")
    parser.add_argument("--model", default=None)
    args = parser.parse_args()

    problem = MLProblem(title=args.title, prompt=args.prompt, domain=args.domain)
    trace = ReasoningTrace(**json.loads(args.trace.read_text(encoding="utf-8")))
    config = AgentRunConfig(provider=args.provider, model=args.model)
    try:
        evaluation, _ = evaluate_trace(problem, trace, config)
        revision, _ = revise_trace(problem, trace, evaluation, config)
    except LLMConfigurationError as exc:
        print(f"CONFIG ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(revision.model_dump(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
