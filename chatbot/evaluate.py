"""Reproduce the seven assignment examples using local aggregate data."""

import os
from pathlib import Path
from unittest.mock import patch

from .app import answer, catalog

EXAMPLES = {
    "best": "Which city has the highest night contribution margin?",
    "worst": "Which city is losing the most money?",
    "free": "Is free delivery profitable?",
    "hour": "Which hours generate the highest losses?",
    "week": "What is the expected night demand next week?",
    "habit": "Do night customers purchase more during the day?",
    "decision": "Should Zippto continue midnight delivery?",
}


def evaluate():
    lines = [
        "# Ask the data | Evaluation",
        "",
        "Run `python -m chatbot.evaluate` from the project root. The seven examples below use deterministic fallback with the local model disabled. The check verifies the expected query, mode and result size. Values come from the published aggregates.",
        "",
        "The optional Ollama integration is tested with simulated API responses only. Live model accuracy has not been measured. The assistant supports seven reviewed queries. The first forecast week is relative to the end of the study.",
        "",
    ]
    with patch.dict(os.environ, {"OLLAMA_MODEL": ""}):
        for i, (key, q) in enumerate(EXAMPLES.items(), 1):
            _, mode, sql, rows, explanation = answer(q)
            assert mode == "Deterministic fallback" and sql == catalog[key][1]
            assert 0 < len(rows) <= 20
            lines.extend(
                [
                    f"## {i}. {q}",
                    "",
                    explanation,
                    "",
                    f"**Passed** · {mode} · {len(rows)} result row(s)",
                    "",
                    "```sql",
                    sql,
                    "```",
                    "",
                ]
            )
    return "\n".join(lines)


if __name__ == "__main__":
    Path("reports/chatbot_evaluation.md").write_text(evaluate(), encoding="utf8")
