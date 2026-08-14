"""
graph.py
--------
The Orchestrator. This is the only file that knows the *order* the
agents run in. Every agent stays swappable/testable in isolation because
none of them import each other directly - the graph is what wires them.

State flows through a single dict (LangGraph's convention) so each node
only has to read what it needs and write what it produces - nobody
mutates another node's fields.
"""

from typing import List, Optional, TypedDict

from langgraph.graph import StateGraph, END

from agents.planner import run_planner, ProjectPlan
from agents.architect import run_architect, ArchitecturePlan
from agents.coder import run_coder, GeneratedFile
from utils.file_generator import write_project, zip_project
from utils.evaluator import evaluate_project, EvaluationReport


class PipelineState(TypedDict, total=False):
    user_prompt: str
    plan: Optional[ProjectPlan]
    architecture: Optional[ArchitecturePlan]
    generated_files: Optional[List[GeneratedFile]]
    project_dir: Optional[str]
    zip_path: Optional[str]
    evaluation: Optional[EvaluationReport]
    error: Optional[str]


def planner_node(state: PipelineState) -> PipelineState:
    try:
        return {"plan": run_planner(state["user_prompt"])}
    except Exception as exc:  # malformed LLM output, network error, etc.
        return {"error": f"Planner failed: {exc}"}


def architect_node(state: PipelineState) -> PipelineState:
    try:
        return {"architecture": run_architect(state["plan"])}
    except Exception as exc:
        return {"error": f"Architect failed: {exc}"}


def coder_node(state: PipelineState) -> PipelineState:
    try:
        files = run_coder(state["plan"], state["architecture"])
        return {"generated_files": files}
    except Exception as exc:
        return {"error": f"Coder failed: {exc}"}


def file_output_node(state: PipelineState) -> PipelineState:
    try:
        project_dir = write_project(state["plan"].project_name, state["generated_files"])
        zip_path = zip_project(project_dir)
        return {"project_dir": project_dir, "zip_path": zip_path}
    except Exception as exc:
        return {"error": f"File generation failed: {exc}"}


def evaluator_node(state: PipelineState) -> PipelineState:
    try:
        report = evaluate_project(
            state["architecture"], state["generated_files"], state["project_dir"]
        )
        return {"evaluation": report}
    except Exception as exc:
        return {"error": f"Evaluation failed: {exc}"}


def _has_error(state: PipelineState) -> str:
    """Conditional edge: stop the pipeline early instead of letting a
    later node crash on missing state (e.g. no plan.project_name)."""
    return "stop" if state.get("error") else "continue"


def build_graph():
    graph = StateGraph(PipelineState)

    graph.add_node("planner", planner_node)
    graph.add_node("architect", architect_node)
    graph.add_node("coder", coder_node)
    graph.add_node("file_output", file_output_node)
    graph.add_node("evaluator", evaluator_node)

    graph.set_entry_point("planner")

    graph.add_conditional_edges("planner", _has_error, {"continue": "architect", "stop": END})
    graph.add_conditional_edges("architect", _has_error, {"continue": "coder", "stop": END})
    graph.add_conditional_edges("coder", _has_error, {"continue": "file_output", "stop": END})
    graph.add_conditional_edges("file_output", _has_error, {"continue": "evaluator", "stop": END})
    graph.add_edge("evaluator", END)

    return graph.compile()


def run_pipeline(user_prompt: str) -> PipelineState:
    app = build_graph()
    return app.invoke({"user_prompt": user_prompt})
