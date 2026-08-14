"""
coder.py
--------
Agent 3 of 3: the Coder.

Job: write the actual source for every file the Architect listed, one
file at a time, IN ORDER. Each new file is generated with the full text
of every previously written file as context - this is what keeps
imports, function names and variable names consistent across files
instead of each file being written in isolation.
"""

from typing import List
from pydantic import BaseModel, Field

from utils.llm_client import get_structured_response
from agents.planner import ProjectPlan
from agents.architect import ArchitecturePlan, FileSpec

SYSTEM_PROMPT = """You are a senior software engineer implementing one
file of a larger project. You will be shown:
1. The overall project plan.
2. The full file tree.
3. The exact file you must write now, and its purpose.
4. The content of files already written (for consistent imports/names).

Write complete, runnable, production-quality code for ONLY the requested
file. No placeholders, no "TODO: implement this", no ellipses. If the
file is documentation (e.g. README.md), write real, useful content."""


class GeneratedFile(BaseModel):
    path: str
    content: str = Field(..., description="Full file content, ready to write to disk")


class _SingleFileResponse(BaseModel):
    content: str


def run_coder(plan: ProjectPlan, architecture: ArchitecturePlan) -> List[GeneratedFile]:
    generated: List[GeneratedFile] = []

    for file_spec in architecture.files:
        context = _build_context(plan, architecture, file_spec, generated)
        response = get_structured_response(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=context,
            schema=_SingleFileResponse,
            temperature=0.1,  # code generation wants low creativity
        )
        generated.append(GeneratedFile(path=file_spec.path, content=response.content))

    return generated


def _build_context(
    plan: ProjectPlan,
    architecture: ArchitecturePlan,
    target: FileSpec,
    already_written: List[GeneratedFile],
) -> str:
    file_tree = "\n".join(f.path for f in architecture.files)
    previous_files = "\n\n".join(
        f"--- {f.path} ---\n{f.content}" for f in already_written
    ) or "(none yet - this is the first file)"

    return f"""Project: {plan.project_name}
Description: {plan.description}
Features: {plan.features}
Dependencies: {architecture.dependencies}

Full file tree:
{file_tree}

Files already written:
{previous_files}

Now write this file:
Path: {target.path}
Purpose: {target.purpose}"""
