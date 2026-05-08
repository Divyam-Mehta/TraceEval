You will receive a real machine-learning or AI-engineering problem supplied by the user.
Generate a structured reasoning trace that a human reviewer could inspect for quality.

Important constraints:
- Do not invent benchmark data, sample tasks, hidden labels, or synthetic ground truth.
- Use only the problem statement and context provided by the user.
- If information is missing, state assumptions explicitly.
- Return only valid JSON.
- Do not include markdown fences.

Problem JSON:
{problem_json}

Return JSON with exactly this shape:
{
  "problem_understanding": "Concise explanation of what the problem is asking and why it matters.",
  "assumptions": ["Assumption 1", "Assumption 2"],
  "step_by_step_reasoning": ["Step 1", "Step 2", "Step 3"],
  "checks_to_perform": ["Concrete diagnostic check 1", "Concrete diagnostic check 2"],
  "decision_points": ["If X is observed, then Y; otherwise Z"],
  "likely_root_causes": ["Likely cause 1", "Likely cause 2"],
  "recommended_actions": ["Specific action 1", "Specific action 2"],
  "final_answer": "Final practical recommendation."
}

Metric and constraint handling:
- Do not invent hard numeric targets unless the user provided them.
- If metrics are needed, recommend defining stakeholder-approved targets.
- You may give example metrics only if clearly labeled as examples.