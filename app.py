"""
app.py
------
The only file the user sees. It has no agent logic of its own - it just
streams the LangGraph pipeline node-by-node so the UI can show live
progress, then renders whatever state came back (plan, file tree, code,
evaluation matrix, download button).
"""

import os
import streamlit as st

from workflows.graph import build_graph

st.set_page_config(page_title="Multi-Agent Coding Assistant", page_icon="🛠️", layout="wide")

STAGE_LABELS = {
    "planner": "🧭 Planner — analysing your request",
    "architect": "🏗️ Architect — designing the file tree",
    "coder": "💻 Coder — writing source files",
    "file_output": "📁 Writing files to disk + zipping",
    "evaluator": "📊 Evaluator — scoring the result",
}

st.title("🛠️ Multi-Agent Coding Assistant")
st.caption("Describe an app in plain English. Planner → Architect → Coder build it for you.")

prompt = st.text_area(
    "What should I build?",
    placeholder="Build a calculator web app with add, subtract, multiply and divide buttons.",
    height=90,
)

generate_clicked = st.button("Generate Project", type="primary", disabled=not prompt.strip())

if generate_clicked:
    if not os.getenv("GROQ_API_KEY"):
        st.error("GROQ_API_KEY is not set. Copy .env.example to .env and add your key, then restart.")
        st.stop()

    graph = build_graph()
    final_state = {}
    progress_box = st.status("Starting pipeline...", expanded=True)

    for update in graph.stream({"user_prompt": prompt}, stream_mode="updates"):
        for node_name, node_output in update.items():
            progress_box.write(STAGE_LABELS.get(node_name, node_name))
            final_state.update(node_output)
            if node_output.get("error"):
                progress_box.update(label="Pipeline stopped early", state="error")
                st.error(node_output["error"])
                st.stop()

    progress_box.update(label="Done", state="complete")
    st.session_state["result"] = final_state

# ---- Render results (persisted in session_state so widget interaction
#      like tab-switching doesn't wipe the last run) ----
result = st.session_state.get("result")

if result:
    plan = result.get("plan")
    architecture = result.get("architecture")
    generated_files = result.get("generated_files")
    evaluation = result.get("evaluation")
    zip_path = result.get("zip_path")

    tab_plan, tab_arch, tab_code, tab_eval, tab_download = st.tabs(
        ["1. Plan", "2. Architecture", "3. Code", "4. Evaluation Matrix", "5. Download"]
    )

    with tab_plan:
        st.subheader(plan.project_name)
        st.write(plan.description)
        st.markdown("**Features**")
        for feat in plan.features:
            st.markdown(f"- {feat}")
        st.markdown("**Tech requirements**")
        st.write(", ".join(plan.tech_requirements))
        st.markdown(f"**Target users:** {plan.target_users}")

    with tab_arch:
        st.markdown("**Folders**")
        for d in architecture.folder_structure:
            st.code(d, language="text")
        st.markdown("**Files**")
        for f in architecture.files:
            st.markdown(f"- `{f.path}` — {f.purpose}")
        st.markdown("**Dependencies**")
        st.write(", ".join(architecture.dependencies) or "None")

    with tab_code:
        file_tabs = st.tabs([f.path for f in generated_files])
        for t, f in zip(file_tabs, generated_files):
            with t:
                lang = "python" if f.path.endswith(".py") else "markdown" if f.path.endswith(".md") else "text"
                st.code(f.content, language=lang)

    with tab_eval:
        st.metric("Overall score", f"{evaluation.overall_score}/100")
        st.table(evaluation.as_table())

    with tab_download:
        with open(zip_path, "rb") as fh:
            st.download_button(
                "⬇️ Download project as .zip",
                data=fh,
                file_name=os.path.basename(zip_path),
                mime="application/zip",
            )
        st.caption(f"Also written to: {result['project_dir']}")
