"""
planner.py
----------
Agent 1 of 3: the Planner.

Job: read the user's one-sentence request and turn it into a structured
brief a human PM would write - what the app does, what features it needs,
and roughly what tech it requires. It does NOT design files or write code;
that discipline (single responsibility per agent) is what section 3 of the
spec calls "Agent Responsibilities".
"""

from typing import List
from pydantic import BaseModel, Field

from utils.llm_client import get_structured_response

SYSTEM_PROMPT = """You are a senior technical Product Manager.
Given a plain-English request for a piece of software, extract:
- a short project name (snake_case, filesystem-safe)
- a one-paragraph description
- a concrete feature list (each feature is a single testable capability)
- the minimal tech requirements needed to build it
- who the target user is

Keep the scope realistic for a small, runnable, single-purpose app.
Do not invent features the user did not ask for or clearly imply."""


class ProjectPlan(BaseModel):
    project_name: str = Field(..., description="snake_case project folder name")
    description: str
    features: List[str] = Field(..., min_length=1)
    tech_requirements: List[str] = Field(..., min_length=1)
    target_users: str


def run_planner(user_prompt: str) -> ProjectPlan:
    return get_structured_response(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=f"User request:\n\"{user_prompt}\"",
        schema=ProjectPlan,
    )
