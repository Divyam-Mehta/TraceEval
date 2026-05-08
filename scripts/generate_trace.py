from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

from src.agent import generate_trace
from src.llm_client import LLMConfigurationError
from src.schemas import AgentRunConfig, MLProblem

load_dotenv()


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a live LLM reasoning trace.")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--title", default="Untitled ML problem")
    parser.add_argument("--domain", default="machine_learning")
    parser.add_argument("--provider", choices=["auto", "openai", "anthropic", "gemini"], default="auto")
    parser.add_argument("--model", default=None)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    problem = MLProblem(title=args.title, prompt=args.prompt, domain=args.domain)
    config = AgentRunConfig(provider=args.provider, model=args.model)
    try:
        trace, response = generate_trace(problem, config)
    except LLMConfigurationError as exc:
        print(f"CONFIG ERROR: {exc}", file=sys.stderr)
        return 2

    payload = trace.model_dump()
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"Wrote trace to {args.out} using {response.provider}/{response.model}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
