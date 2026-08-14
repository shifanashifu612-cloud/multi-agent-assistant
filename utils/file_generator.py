"""
file_generator.py
------------------
Turns the Coder agent's in-memory output into real files on disk, then
packages them into a ZIP the user can download. This module has no idea
an LLM exists - it just takes (path, content) pairs. Keeping it
LLM-agnostic makes it trivially unit-testable.
"""

import os
import shutil
from typing import List

from agents.coder import GeneratedFile

GENERATED_ROOT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "generated_projects")


def write_project(project_name: str, files: List[GeneratedFile]) -> str:
    """Writes every generated file to disk under generated_projects/<name>/.
    Returns the absolute path to the project folder."""
    project_dir = os.path.join(GENERATED_ROOT, project_name)
    os.makedirs(project_dir, exist_ok=True)

    for file in files:
        full_path = os.path.join(project_dir, file.path)
        os.makedirs(os.path.dirname(full_path) or project_dir, exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(file.content)

    return project_dir


def zip_project(project_dir: str) -> str:
    """Zips the project folder. Returns the path to the .zip file."""
    archive_path = shutil.make_archive(project_dir, "zip", root_dir=project_dir)
    return archive_path
