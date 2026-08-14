"""
architect.py
------------
Agent 2 of 3: the Architect.

Job: take the Planner's brief and turn it into an engineering blueprint -
a file tree and a dependency list. This is the hand-off point where
"what to build" becomes "which files, doing what, in what order".

The Coder agent (next stage) treats this output as its ground truth, so
the schema forces every file to state its own purpose - that purpose
becomes the Coder's per-file instruction.
"""

from typing import List
from pydantic import BaseModel, Field

from utils.llm_client import get_structured_response
from agents.planner import ProjectPlan

SYSTEM_PROMPT = """You are a senior software architect.
Given a project plan, design a minimal, runnable file structure.

Rules:
- Include every file needed to run the project (entry point, config,
  README, requirements/package file if applicable).
- Order files so that dependencies (e.g. a module used by app.py) are
  listed before the files that import them - the Coder agent will
  generate files in this exact order.
- Each file needs a one-sentence "purpose" that fully describes what
  code must go in it - the next agent only sees this description.
- List third-party dependencies actually needed to run the code.
- Keep the tree small (aim for 4-10 files) - this must stay easy for a
  human to review, not an enterprise codebase."""


class FileSpec(BaseModel):
    path: str = Field(..., description="Relative file path, e.g. 'app.py'")
    purpose: str = Field(..., description="What this file must contain/do")


class ArchitecturePlan(BaseModel):
    folder_structure: List[str] = Field(
        ..., description="Directories to create, e.g. ['static/', 'templates/']"
    )
    files: List[FileSpec] = Field(..., min_length=1)
    dependencies: List[str] = Field(
        default_factory=list, description="pip-installable package names"
    )


def run_architect(plan: ProjectPlan) -> ArchitecturePlan:
    user_prompt = (
        f"Project plan:\n"
        f"Name: {plan.project_name}\n"
        f"Description: {plan.description}\n"
        f"Features: {plan.features}\n"
        f"Tech requirements: {plan.tech_requirements}"
    )
    return get_structured_response(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        schema=ArchitecturePlan,
    )
