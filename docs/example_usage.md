# Example Usage

```bash
python scripts/run_agent.py \
  --provider openai \
  --prompt "A defect detection model works on validation images but misses scratches on reflective sheet-metal parts in production. Diagnose likely causes and propose next steps." \
  --title "Reflective sheet-metal defect detection failure" \
  --domain computer_vision \
  --print-markdown
```

The command writes:

- `results/llm_agent_report.json`
- `results/llm_agent_report.md`

The report contains the original trace, the LLM reviewer score, the revised trace, the revised score and the score delta.
