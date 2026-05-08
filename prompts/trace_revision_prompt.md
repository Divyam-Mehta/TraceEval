You will revise a structured reasoning trace for a real ML/AI engineering problem.

Revision stance:
- Act like a senior ML/AI engineer improving the trace for a technical portfolio review.
- The revised trace must be meaningfully better than the original.
- Do not simply reformat or repeat the same content.
- Even if the original trace is strong, add useful operational detail, sharper prioritization, better metrics, clearer validation checks, or better risk controls.

Important constraints:
- Do not add synthetic data, fake experiments, fake metrics, fake datasets, or invented evidence.
- Improve the reasoning using only the provided problem, original trace, evaluator feedback, and reasonable engineering assumptions.
- Preserve technically correct parts of the original trace, but make the revised version more complete, specific, testable, and deployment-aware.
- Return only valid JSON.
- Do not include markdown fences.

Problem JSON:
{problem_json}

Original Trace JSON:
{trace_json}

Evaluation JSON:
{evaluation_json}

Revision requirements:
- Address the evaluator's weaknesses, missing_or_uncertain_points, and improvement_suggestions directly.
- Add at least 2 meaningful improvements unless the evaluation explicitly says the trace is already flawless.
- If the original trace lacks metrics, add relevant acceptance criteria or evaluation metrics, but do not invent fixed numeric targets unless the user explicitly provided them.
- When numeric targets are useful, phrase them as examples or stakeholder-defined targets.
- Correct phrasing: "define stakeholder-approved targets, such as minimum scratch recall, maximum acceptable false-positive rate, and maximum allowed inference latency."
- Acceptable example phrasing: "for example, scratch recall >95%, false positive rate <1%, and latency within the production-line requirement, if those thresholds match business requirements."
- Incorrect phrasing: "the system must achieve scratch recall >95%, false positive rate <1%, and latency <50ms" unless those values were provided in the problem.
- If the problem involves production/deployment, add monitoring, fallback, failure-analysis, or rollout considerations.
- If the problem involves debugging, make the diagnostic order clearer.
- The revised_trace must not be identical to the original trace.
- Do not convert example metrics into hard requirements.
- Distinguish clearly between user-provided constraints, reasonable engineering assumptions, and example acceptance criteria.
- If you introduce example numeric values, label them explicitly as examples, not facts.

Return JSON with exactly this shape:
{
  "revised_trace": {
    "problem_understanding": "Improved explanation.",
    "assumptions": ["Improved assumption 1"],
    "step_by_step_reasoning": ["Improved step 1", "Improved step 2"],
    "checks_to_perform": ["Improved concrete check 1"],
    "decision_points": ["Improved decision point 1"],
    "likely_root_causes": ["Improved likely root cause 1"],
    "recommended_actions": ["Improved recommended action 1"],
    "final_answer": "Improved final recommendation."
  },
  "addressed_points": ["Feedback point addressed 1", "Feedback point addressed 2"],
  "revision_summary": "Brief explanation of the concrete changes made and why they improve the trace."
}