"""
evaluator.py
------------
The Evaluation Matrix.

This is a lightweight "Reviewer" step (the spec's stretch goal) that
scores every project the pipeline generates, the same way a human
reviewer would score the intern's own submission in Section 10 of the
brief - a weighted rubric, not a single pass/fail flag.

Each criterion is checked automatically against the files actually on
disk, so the score is reproducible and doesn't depend on the LLM's own
opinion of its work.
"""

import ast
import os
from dataclasses import dataclass
from typing import List

from agents.architect import ArchitecturePlan
from agents.coder import GeneratedFile

# name -> weight (must sum to 100)
CRITERIA_WEIGHTS = {
    "completeness": 30,   # every planned file was actually generated
    "syntax_validity": 30,  # python files parse without SyntaxError
    "structure_adherence": 20,  # generated tree matches the architecture
    "documentation": 20,  # a README with real content exists
}


@dataclass
class CriterionResult:
    name: str
    weight: int
    score_pct: float  # 0-100, this criterion only
    detail: str


@dataclass
class EvaluationReport:
    results: List[CriterionResult]
    overall_score: float  # 0-100, weighted

    def as_table(self):
        """Rows ready for st.dataframe / st.table."""
        return [
            {
                "Criterion": r.name.replace("_", " ").title(),
                "Weight": f"{r.weight}%",
                "Score": f"{r.score_pct:.0f}%",
                "Detail": r.detail,
            }
            for r in self.results
        ]


def evaluate_project(
    architecture: ArchitecturePlan,
    generated_files: List[GeneratedFile],
    project_dir: str,
) -> EvaluationReport:
    results = [
        _check_completeness(architecture, generated_files),
        _check_syntax_validity(generated_files),
        _check_structure_adherence(architecture, project_dir),
        _check_documentation(generated_files),
    ]
    overall = sum(r.score_pct * r.weight for r in results) / 100
    return EvaluationReport(results=results, overall_score=round(overall, 1))


def _check_completeness(architecture, generated_files) -> CriterionResult:
    planned = {f.path for f in architecture.files}
    written = {f.path for f in generated_files}
    missing = planned - written
    score = 100 * len(written & planned) / max(len(planned), 1)
    detail = "All planned files generated." if not missing else f"Missing: {sorted(missing)}"
    return CriterionResult("completeness", CRITERIA_WEIGHTS["completeness"], score, detail)


def _check_syntax_validity(generated_files) -> CriterionResult:
    py_files = [f for f in generated_files if f.path.endswith(".py")]
    if not py_files:
        return CriterionResult(
            "syntax_validity", CRITERIA_WEIGHTS["syntax_validity"], 100, "No Python files to check."
        )
    broken = []
    for f in py_files:
        try:
            ast.parse(f.content)
        except SyntaxError as e:
            broken.append(f"{f.path} ({e.msg}, line {e.lineno})")
    score = 100 * (len(py_files) - len(broken)) / len(py_files)
    detail = "All Python files parse cleanly." if not broken else f"Syntax errors: {broken}"
    return CriterionResult("syntax_validity", CRITERIA_WEIGHTS["syntax_validity"], score, detail)


def _check_structure_adherence(architecture, project_dir) -> CriterionResult:
    expected_dirs = [d.rstrip("/") for d in architecture.folder_structure]
    if not expected_dirs:
        return CriterionResult(
            "structure_adherence", CRITERIA_WEIGHTS["structure_adherence"], 100, "No sub-folders were planned."
        )
    present = [d for d in expected_dirs if os.path.isdir(os.path.join(project_dir, d))]
    score = 100 * len(present) / len(expected_dirs)
    detail = "Folder tree matches the architecture." if score == 100 else f"Missing folders: {set(expected_dirs) - set(present)}"
    return CriterionResult("structure_adherence", CRITERIA_WEIGHTS["structure_adherence"], score, detail)


def _check_documentation(generated_files) -> CriterionResult:
    readme = next((f for f in generated_files if f.path.lower() == "readme.md"), None)
    if readme is None:
        return CriterionResult("documentation", CRITERIA_WEIGHTS["documentation"], 0, "No README.md was generated.")
    word_count = len(readme.content.split())
    score = 100 if word_count >= 40 else round(100 * word_count / 40)
    detail = f"README.md present ({word_count} words)."
    return CriterionResult("documentation", CRITERIA_WEIGHTS["documentation"], score, detail)
