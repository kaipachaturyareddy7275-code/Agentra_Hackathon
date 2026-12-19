
import sys
from pathlib import Path

# Add AGENTRA project root to Python import path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import pandas as pd

import json
import os
import urllib.error
import urllib.request

try:
    API_BASE_URL = st.secrets.get(
        "AGENTRA_API_URL",
        os.getenv("AGENTRA_API_URL", "http://127.0.0.1:8000")
    ).rstrip("/")
except Exception:
    API_BASE_URL = os.getenv(
        "AGENTRA_API_URL",
        "http://127.0.0.1:8000"
    ).rstrip("/")


def api_request(method, path, payload=None, timeout=30):
    data = None
    headers = {}

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(
        f"{API_BASE_URL}{path}",
        data=data,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Backend API returned HTTP {error.code}: {detail[:500]}"
        ) from error
    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Could not connect to AGENTRA backend at {API_BASE_URL}: "
            f"{error.reason}"
        ) from error

# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="AGENTRA | Command Center",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------
# CUSTOM HIGH-TECH UI
# -----------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

.stApp {
    background:
        radial-gradient(ellipse at 15% 0%, #14244a 0%, transparent 40%),
        radial-gradient(ellipse at 90% 20%, #251542 0%, transparent 35%),
        #080d1a;
    color: #e8efff;
    font-family: 'Inter', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background: #0b1223;
    border-right: 1px solid #1d2b47;
}

[data-testid="stSidebar"] * {
    color: #dce6ff;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #f0f5ff !important;
}

p, label {
    color: #a8b7d4;
}

.hero {
    background: linear-gradient(120deg, #111e38, #17152f);
    border: 1px solid #263b62;
    border-radius: 18px;
    padding: 27px 30px;
    margin-bottom: 25px;
    box-shadow: 0 0 35px rgba(39, 113, 255, 0.08);
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 34px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #ffffff;
}

.hero-subtitle {
    color: #9eb1d5;
    font-size: 14px;
    margin-top: 5px;
}

.status-pill {
    display: inline-block;
    padding: 7px 13px;
    border-radius: 30px;
    color: #64f2c2;
    background: rgba(38, 220, 163, 0.10);
    border: 1px solid rgba(38, 220, 163, 0.35);
    font-size: 12px;
    letter-spacing: 1px;
    font-weight: 700;
}

.metric-card {
    background: linear-gradient(145deg, #141f37, #10172a);
    border: 1px solid #263957;
    border-radius: 15px;
    padding: 20px;
    min-height: 125px;
    box-shadow: 0 5px 25px rgba(0,0,0,0.18);
}

.metric-label {
    color: #91a5c8;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1.2px;
}

.metric-value {
    color: #f2f6ff;
    font-size: 32px;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    margin-top: 10px;
}

.metric-accent {
    color: #69aaff;
}

.section-heading {
    font-family: 'Space Grotesk', sans-serif;
    color: #dce8ff;
    font-size: 19px;
    font-weight: 600;
    margin: 25px 0 15px 0;
}

.agent-card {
    background: linear-gradient(145deg, #15223b, #10182b);
    border: 1px solid #2a4268;
    border-radius: 14px;
    padding: 19px 10px;
    text-align: center;
    min-height: 105px;
}

.agent-icon {
    font-size: 25px;
    margin-bottom: 7px;
}

.agent-name {
    color: #e7efff;
    font-weight: 600;
    font-size: 13px;
}

.agent-role {
    color: #8da5cb;
    font-size: 11px;
    margin-top: 5px;
}

.pipeline-arrow {
    color: #6c9dff;
    font-size: 23px;
    text-align: center;
    padding-top: 25px;
}

.info-panel {
    background: #101a2e;
    border: 1px solid #263957;
    border-radius: 14px;
    padding: 20px;
}

.small-muted {
    color: #8da2c5;
    font-size: 12px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #263957;
    border-radius: 12px;
}

.stButton > button {
    background: linear-gradient(100deg, #2869e8, #7954dc);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
    padding: 9px 18px;
}

.stButton > button:hover {
    border: 1px solid #85aaff;
    color: white;
    box-shadow: 0 0 18px rgba(73, 132, 255, 0.3);
}

div[role="radiogroup"] label {
    background: #111c31;
    border: 1px solid #263957;
    border-radius: 9px;
    padding: 10px;
    margin-bottom: 7px;
}

hr {
    border-color: #263957;
}

/* TASK INPUT VISIBILITY FIX */
[data-testid="stSidebar"] [data-testid="stTextArea"] textarea {
    background-color: #f8fafc !important;
    color: #172033 !important;
    -webkit-text-fill-color: #172033 !important;
    caret-color: #2563eb !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    border: 1px solid #64748b !important;
    border-radius: 10px !important;
}

[data-testid="stSidebar"] [data-testid="stTextArea"] textarea::placeholder {
    color: #64748b !important;
    -webkit-text-fill-color: #64748b !important;
    opacity: 1 !important;
}

</style>
""", unsafe_allow_html=True)


# -----------------------------------------
# LOAD DATABASE
# -----------------------------------------

try:
    workflows = api_request("GET", "/api/workflows")
    stats = api_request("GET", "/api/workflows/stats")
    if not isinstance(workflows, list):
        workflows = []
except Exception as error:
    workflows = []
    stats = {
        "total_workflows": 0,
        "completed_workflows": 0,
        "failed_workflows": 0,
        "total_retries": 0,
        "total_revisions": 0,
        "average_execution_time": 0
    }
    st.error(f"Backend connection issue: {error}")

total = stats["total_workflows"] or 0
completed = stats["completed_workflows"] or 0
failed = stats["failed_workflows"] or 0
retries = stats["total_retries"] or 0
revisions = stats["total_revisions"] or 0

success_rate = (completed / total * 100) if total else 0


# -----------------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------------

with st.sidebar:

    st.markdown("""
    <div style="padding:15px 5px 25px 5px;">
        <div style="font-size:30px;color:#73aaff;font-weight:800;">
            ◈ AGENTRA
        </div>
        <div style="font-size:11px;color:#8298bd;letter-spacing:2px;">
            INTELLIGENT CONTROL SYSTEM
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Workflow History",
            "Analytics",
            "Database Management"
        ],
        label_visibility="visible"
    )

    # NEW WORKFLOW LAUNCHER
    st.divider()
    st.markdown("### NEW WORKFLOW")

    task_input = st.text_area(
        "Enter your task",
        placeholder="Type your task here. Example: Design a student notes management system...",
        height=180,
        key="task_input",
        help="You can type normally or paste a task. AGENTRA will pass this text to the workflow coordinator."
    )

    run_workflow = st.button(
        "🚀 RUN WORKFLOW",
        width="stretch"
    )

    st.divider()

    st.markdown("### SYSTEM STATUS")

    st.markdown("""
    <div style="color:#5de5b4;font-size:13px;">
        ● DATABASE CONNECTED
    </div>
    <div style="color:#5de5b4;font-size:13px;margin-top:8px;">
        ● DASHBOARD ONLINE
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<div style='color:#778baa;font-size:11px;margin-top:35px;'>"
        "AGENTRA v1.0.0<br>Multi-Agent Coordination Engine"
        "</div>",
        unsafe_allow_html=True
    )


# -----------------------------------------
# HERO HEADER
# -----------------------------------------

st.markdown("""
<div class="hero">
    <div style="display:flex;justify-content:space-between;
                align-items:center;flex-wrap:wrap;gap:15px;">
        <div>
            <div class="hero-title">AGENTRA COMMAND CENTER</div>
            <div class="hero-subtitle">
                Multi-Agent Intelligence • Workflow Coordination • Reliability Monitoring
            </div>
        </div>
        <div class="status-pill">● SYSTEM ONLINE</div>
    </div>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------
# EXECUTE WORKFLOW
# -----------------------------------------

if run_workflow:
    clean_task = task_input.strip()

    if not clean_task:
        st.sidebar.warning("Please enter a task before running the workflow.")
    else:
        try:
            with st.spinner("AGENTRA agents are processing your task..."):
                result = api_request(
                    "POST",
                    "/api/workflows",
                    {"task": clean_task},
                    timeout=1200
                )

            st.session_state["latest_result"] = result
            st.rerun()

        except Exception as error:
            st.sidebar.error(f"Workflow could not be executed: {error}")
            st.exception(error)

# -----------------------------------------
# LATEST WORKFLOW RESULT
# -----------------------------------------

latest_result = st.session_state.get("latest_result")

if latest_result:
    st.markdown("## Latest Workflow Result")

    if latest_result.get("status") == "completed":
        st.success(
            f"Workflow #{latest_result.get('workflow_id', 'N/A')} completed successfully."
        )
    else:
        st.error(
            f"Workflow #{latest_result.get('workflow_id', 'N/A')} finished with status: "
            f"{latest_result.get('status', 'unknown')}"
        )

    result_col1, result_col2 = st.columns([3, 1])
    with result_col1:
        st.write("**Task:**", latest_result.get("task", "Not available"))
    with result_col2:
        if st.button("CLEAR RESULT", key="clear_latest_result"):
            del st.session_state["latest_result"]
            st.rerun()

    result_metrics = latest_result.get("metrics", {})
    if result_metrics:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Execution Time", f"{result_metrics.get('execution_time_seconds', 0):.4f} s")
        m2.metric("Agent Executions", result_metrics.get("total_agent_executions", 0))
        m3.metric("Retries", result_metrics.get("retries", 0))
        m4.metric("Revisions", result_metrics.get("revisions", 0))

    with st.expander("View full workflow output"):
        st.json(latest_result)

# -----------------------------------------
# OVERVIEW
# -----------------------------------------

if page == "Overview":

    st.markdown("## System Overview")
    st.caption("Real-time summary of recorded AGENTRA workflows.")

    c1, c2, c3, c4 = st.columns(4)

    metrics = [
        (c1, "TOTAL WORKFLOWS", total),
        (c2, "SUCCESS RATE", f"{success_rate:.1f}%"),
        (c3, "FAILED WORKFLOWS", failed),
        (c4, "TOTAL RETRIES", retries)
    ]

    for column, label, value in metrics:
        with column:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value metric-accent">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="section-heading">AGENT EXECUTION PIPELINE</div>',
                unsafe_allow_html=True)

    agents = [
        ("🔍", "RESEARCHER", "Information gathering"),
        ("⚙️", "DEVELOPER", "Solution generation"),
        ("🛡️", "REVIEWER", "Quality review"),
        ("🧪", "TESTER", "Validation")
    ]

    cols = st.columns([5, 1, 5, 1, 5, 1, 5])

    for i, (icon, name, role) in enumerate(agents):
        with cols[i * 2]:
            st.markdown(f"""
            <div class="agent-card">
                <div class="agent-icon">{icon}</div>
                <div class="agent-name">{name}</div>
                <div class="agent-role">{role}</div>
            </div>
            """, unsafe_allow_html=True)

        if i < 3:
            with cols[i * 2 + 1]:
                st.markdown(
                    '<div class="pipeline-arrow">→</div>',
                    unsafe_allow_html=True
                )

    st.markdown('<div class="section-heading">RECENT WORKFLOWS</div>',
                unsafe_allow_html=True)

    if workflows:
        recent = pd.DataFrame(workflows[:5])

        columns_to_show = [
            "id", "task", "status", "execution_time",
            "retries", "revisions"
        ]

        st.dataframe(
            recent[columns_to_show],
            width="stretch",
            hide_index=True
        )
    else:
        st.info("No workflows recorded yet.")


# -----------------------------------------
# WORKFLOW HISTORY
# -----------------------------------------

elif page == "Workflow History":

    st.markdown("## Workflow History")
    st.caption("Explore previously executed workflows.")

    if workflows:

        history = pd.DataFrame(workflows)

        st.dataframe(
            history,
            width="stretch",
            hide_index=True
        )

        selected_id = st.selectbox(
            "Inspect a workflow",
            [w["id"] for w in workflows]
        )

        selected = next(
            w for w in workflows if w["id"] == selected_id
        )

        st.markdown("### Workflow Details")

        st.json(selected)

    else:
        st.info("No workflow records available.")


# -----------------------------------------
# ANALYTICS
# -----------------------------------------

elif page == "Analytics":

    st.markdown("## Workflow Analytics")
    st.caption("Performance statistics from saved workflow executions.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-heading">WORKFLOW STATUS</div>',
                    unsafe_allow_html=True)

        status_data = pd.DataFrame({
            "Status": ["Completed", "Failed"],
            "Workflows": [completed, failed]
        })

        st.bar_chart(
            status_data,
            x="Status",
            y="Workflows"
        )

    with col2:
        st.markdown('<div class="section-heading">RELIABILITY METRICS</div>',
                    unsafe_allow_html=True)

        st.markdown(f"""
        <div class="info-panel">
            <p>Average Execution Time</p>
            <h2>{(stats["average_execution_time"] or 0):.4f} sec</h2>
            <hr>
            <p>Total Retries</p>
            <h2>{retries}</h2>
            <hr>
            <p>Total Revisions</p>
            <h2>{revisions}</h2>
        </div>
        """, unsafe_allow_html=True)

    if workflows:
        st.markdown('<div class="section-heading">EXECUTION TIME BY WORKFLOW</div>',
                    unsafe_allow_html=True)

        execution_data = pd.DataFrame(workflows)

        st.bar_chart(
            execution_data,
            x="id",
            y="execution_time"
        )


# -----------------------------------------
# DATABASE MANAGEMENT
# -----------------------------------------

elif page == "Database Management":

    st.markdown("## Database Management")
    st.caption("Inspect and manage stored workflow records.")

    st.metric("Stored Records", total)

    if workflows:

        selected_id = st.selectbox(
            "Select workflow to delete",
            [w["id"] for w in workflows]
        )

        selected = next(
            w for w in workflows if w["id"] == selected_id
        )

        st.markdown("### Selected Record")
        st.write("Task:", selected["task"])
        st.write("Status:", selected["status"])

        confirm = st.checkbox(
            "I confirm that I want to delete this workflow."
        )

        if st.button("DELETE WORKFLOW", type="primary"):

            if confirm:
                try:
                    delete_result = api_request(
                        "DELETE",
                        f"/api/workflows/{selected_id}"
                    )
                    deleted = delete_result.get("deleted", False)
                except Exception as error:
                    st.error(f"Could not delete workflow: {error}")
                    deleted = False

                if deleted:
                    st.success(
                        f"Workflow #{selected_id} deleted successfully."
                    )
                    st.rerun()
                else:
                    st.error("Workflow could not be deleted.")

            else:
                st.warning("Please confirm before deleting.")

    else:
        st.info("The database is currently empty.")


# -----------------------------------------
# FOOTER
# -----------------------------------------

st.divider()

st.markdown("""
<div style="text-align:center;color:#7185a8;font-size:11px;
            letter-spacing:1px;padding:10px;">
    ◈ AGENTRA • INTELLIGENT MULTI-AGENT SYSTEM • 2026
</div>
""", unsafe_allow_html=True)
