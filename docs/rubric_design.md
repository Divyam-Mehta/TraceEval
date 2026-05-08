# Rubric Design

The LLM reviewer scores each trace on six dimensions from 1 to 5:

| Dimension | Meaning |
|---|---|
| `technical_correctness` | Are the technical claims plausible and accurate? |
| `logical_consistency` | Does the reasoning flow without contradiction? |
| `completeness` | Does it cover the important angles needed for the specific problem? |
| `clarity` | Is the structure readable and concise? |
| `actionability` | Are the suggested checks and actions concrete? |
| `domain_awareness` | Does the trace use appropriate domain-specific reasoning? |

The evaluator reviews the trace against the user's actual problem statement and context.
