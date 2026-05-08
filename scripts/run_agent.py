from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

from src.agent import run_agent
from src.llm_client import LLMConfigurationError
from src.report_writer import render_markdown, write_json_report, write_markdown_report
from src.schemas import AgentRunConfig, MLProblem

load_dotenv()


def main() -> int:
    parser = argparse.ArgumentParser(description="Run TraceEval-ML as a live LLM agent.")
    parser.add_argument("--prompt", default=None, help="Real ML/AI problem statement.")
    parser.add_argument("--prompt-file", type=Path, default=None, help="Text file containing the problem statement.")
    parser.add_argument("--title", default="Untitled ML problem")
    parser.add_argument("--domain", default="machine_learning")
    parser.add_argument("--context", default="")
    parser.add_argument("--provider", choices=["auto", "openai", "anthropic", "gemini"], default="auto")
    parser.add_argument("--model", default=None)
    parser.add_argument("--temperature", type=float, default=0.2)
    parser.add_argument("--print-markdown", action="store_true")
    args = parser.parse_args()

    if args.prompt_file:
        if not args.prompt_file.exists():
            print(f"ERROR: prompt file not found: {args.prompt_file}", file=sys.stderr)
            return 2
        prompt = args.prompt_file.read_text(encoding="utf-8")
    else:
        prompt = args.prompt

    if not prompt or len(prompt.strip()) < 10:
        print("ERROR: provide a real problem with --prompt or --prompt-file.", file=sys.stderr)
        return 2

    problem = MLProblem(
        title=args.title,
        prompt=prompt.strip(),
        domain=args.domain,
        context=args.context,
    )
    config = AgentRunConfig(provider=args.provider, model=args.model, temperature=args.temperature)

    try:
        report = run_agent(problem, config)
    except LLMConfigurationError as exc:
        print(f"CONFIG ERROR: {exc}", file=sys.stderr)
        return 2

    json_path = write_json_report(report)
    md_path = write_markdown_report(report)
    print(f"Completed using {report.provider} / {report.model}")
    print(f"JSON report: {json_path.relative_to(ROOT)}")
    print(f"Markdown report: {md_path.relative_to(ROOT)}")
    print(f"Score delta: {report.score_delta():+.2f}")

    if args.print_markdown:
        print("\n" + render_markdown(report))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
