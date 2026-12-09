"""
BriefCase AI — Animated Frontend

A Streamlit app that visualizes the multi-agent pipeline in real-time.
Connects to the backend via WebSocket for live status updates.

Run with: streamlit run frontend.py
"""

import asyncio
import base64
import json
import time
from pathlib import Path

import streamlit as st
import websockets

# ============ PAGE CONFIG ============
st.set_page_config(
    page_title="BriefCase AI",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============ CUSTOM CSS ============
st.markdown("""
<style>
    /* Dark theme */
    .stApp {
        background: linear-gradient(135deg, #1e1e2e 0%, #2d2d44 100%);
    }
    
    /* Agent box animations */
    @keyframes pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.7; transform: scale(1.05); }
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .agent-box {
        background: #2d2d44;
        border: 2px solid #3d3d54;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        transition: all 0.3s ease;
        animation: slideIn 0.5s ease;
    }
    
    .agent-box.working {
        border-color: #f59e0b;
        animation: pulse 1.5s infinite;
        box-shadow: 0 0 20px rgba(245, 158, 11, 0.3);
    }
    
    .agent-box.done {
        border-color: #10b981;
        background: #1e3a2e;
    }
    
    .agent-box.failed {
        border-color: #ef4444;
        background: #3a1e1e;
    }
    
    .agent-icon {
        font-size: 48px;
        margin-bottom: 10px;
    }
    
    .agent-name {
        font-size: 18px;
        font-weight: 600;
        color: #e5e7eb;
        margin-bottom: 5px;
    }
    
    .agent-status {
        font-size: 14px;
        color: #9ca3af;
    }
    
    .agent-time {
        font-size: 12px;
        color: #6b7280;
        margin-top: 5px;
    }
    
    /* Contradiction card */
    .contradiction-card {
        background: #2d2d44;
        border-left: 4px solid #ef4444;
        border-radius: 8px;
        padding: 20px;
        margin: 15px 0;
        animation: slideIn 0.5s ease;
    }
    
    .contradiction-card.medium {
        border-left-color: #f59e0b;
    }
    
    .contradiction-card.low {
        border-left-color: #3b82f6;
    }
    
    .contradiction-title {
        font-size: 18px;
        font-weight: 600;
        color: #e5e7eb;
        margin-bottom: 10px;
    }
    
    .contradiction-detail {
        color: #d1d5db;
        margin-bottom: 15px;
        line-height: 1.6;
    }
    
    .contradiction-source {
        background: #1e1e2e;
        border-radius: 6px;
        padding: 12px;
        margin: 8px 0;
        font-family: monospace;
        font-size: 13px;
        color: #9ca3af;
    }
    
    .contradiction-why {
        background: #1e3a2e;
        border-radius: 6px;
        padding: 12px;
        margin-top: 10px;
        color: #a7f3d0;
        font-size: 14px;
    }
    
    /* Progress bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #f59e0b 0%, #10b981 100%);
    }
    
    /* Upload zone */
    .uploadedFile {
        background: #2d2d44;
        border: 2px dashed #3d3d54;
        border-radius: 12px;
        padding: 30px;
        text-align: center;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #e5e7eb !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #f59e0b 0%, #ef4444 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px rgba(239, 68, 68, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# ============ AGENT CONFIG ============
AGENTS = [
    {"id": "clerk", "icon": "📥", "name": "Document Clerk", "label": "Classifying documents"},
    {"id": "timeline", "icon": "🕐", "name": "Timeline Builder", "label": "Reconstructing events"},
    {"id": "contradiction", "icon": "⚔️", "name": "Contradiction Detective", "label": "Cross-examining"},
    {"id": "legal", "icon": "⚖️", "name": "Legal Analyst", "label": "Analyzing charges"},
    {"id": "brief", "icon": "📋", "name": "Brief Writer", "label": "Compiling brief"},
]

# ============ SESSION STATE ============
if "agent_states" not in st.session_state:
    st.session_state.agent_states = {agent["id"]: "waiting" for agent in AGENTS}
if "agent_times" not in st.session_state:
    st.session_state.agent_times = {}
if "result" not in st.session_state:
    st.session_state.result = None
if "analyzing" not in st.session_state:
    st.session_state.analyzing = False

# ============ HEADER ============
st.title("⚖️ BriefCase AI")
st.markdown("**Multi-Agent Criminal Case File Intelligence**")
st.markdown("Upload case documents. Watch 5 AI agents analyze them in real-time.")
st.markdown("---")

# ============ UPLOAD SECTION ============
col1, col2 = st.columns([2, 1])

with col1:
    uploaded_files = st.file_uploader(
        "📁 Upload Case Documents (PDF/Images)",
        type=["pdf", "png", "jpg", "jpeg"],
        accept_multiple_files=True,
        help="Upload FIR, witness statements, charge sheet, medical reports, etc."
    )

with col2:
    case_title = st.text_input(
        "Case Title",
        value="State vs. Rohan Verma",
        placeholder="Enter case name"
    )

start_button = st.button(
    "🚀 Start Analysis",
    disabled=not uploaded_files or st.session_state.analyzing,
    use_container_width=True
)

st.markdown("---")

# ============ AGENT PIPELINE VISUALIZATION ============
st.subheader("🤖 Agent Pipeline")

# Create columns for agents
cols = st.columns(len(AGENTS))

agent_placeholders = {}
for i, agent in enumerate(AGENTS):
    with cols[i]:
        agent_placeholders[agent["id"]] = st.empty()

# Status and progress
status_placeholder = st.empty()
progress_placeholder = st.empty()

st.markdown("---")

# ============ RESULTS SECTION ============
results_placeholder = st.empty()

# ============ HELPER FUNCTIONS ============

def render_agent_box(agent_id: str, state: str, elapsed: float = 0):
    """Render an agent box with the given state."""
    agent = next(a for a in AGENTS if a["id"] == agent_id)
    
    state_class = state
    state_emoji = {"waiting": "⏸️", "working": "🔄", "done": "✅", "failed": "❌"}[state]
    
    time_text = f"{elapsed}s" if elapsed > 0 else ""
    
    html = f"""
    <div class="agent-box {state_class}">
        <div class="agent-icon">{agent['icon']}</div>
        <div class="agent-name">{agent['name']}</div>
        <div class="agent-status">{state_emoji} {state.capitalize()}</div>
        <div class="agent-time">{time_text}</div>
    </div>
    """
    
    agent_placeholders[agent_id].markdown(html, unsafe_allow_html=True)


def render_contradiction_card(contradiction: dict):
    """Render a contradiction card."""
    severity = contradiction.get("severity", "Medium").lower()
    
    html = f"""
    <div class="contradiction-card {severity}">
        <div class="contradiction-title">
            {'🔴' if severity == 'high' else '🟠' if severity == 'medium' else '🔵'} 
            {contradiction.get('title', 'Untitled')}
        </div>
        <div class="contradiction-detail">{contradiction.get('detail', '')}</div>
        <div class="contradiction-source">
            📄 {contradiction.get('source_1_doc', '?')}: "{contradiction.get('source_1_quote', '')[:100]}..."
        </div>
        <div class="contradiction-source">
            📄 {contradiction.get('source_2_doc', '?')}: "{contradiction.get('source_2_quote', '')[:100]}..."
        </div>
        <div class="contradiction-why">
            💡 <strong>Why it matters:</strong> {contradiction.get('why_it_matters', '')}
        </div>
    </div>
    """
    
    return html


async def run_analysis(files_data, title):
    """Run the analysis pipeline via WebSocket."""
    uri = "ws://127.0.0.1:8000/ws/analyze"
    
    try:
        async with websockets.connect(uri) as websocket:
            # Send upload request
            await websocket.send(json.dumps({
                "title": title,
                "files": files_data,
            }))
            
            # Listen for status updates
            async for message in websocket:
                status = json.loads(message)
                
                agent = status.get("agent")
                state = status.get("state")
                elapsed = status.get("elapsed_seconds", 0)
                detail = status.get("detail", "")
                
                # Update UI
                if agent in st.session_state.agent_states:
                    st.session_state.agent_states[agent] = state
                    st.session_state.agent_times[agent] = elapsed
                    render_agent_box(agent, state, elapsed)
                
                # Update status text
                if state == "working":
                    status_placeholder.info(f"🔄 {detail}")
                elif state == "done":
                    status_placeholder.success(f"✅ {detail}")
                elif state == "failed":
                    status_placeholder.error(f"❌ {detail}")
                
                # Update progress
                completed = sum(1 for s in st.session_state.agent_states.values() if s == "done")
                progress = completed / len(AGENTS)
                progress_placeholder.progress(progress)
                
                # Check if complete
                if status.get("state") == "complete":
                    st.session_state.result = status.get("result")
                    return True
                    
    except Exception as e:
        st.error(f"❌ Analysis failed: {e}")
        return False


# ============ MAIN LOGIC ============

# Initialize agent boxes
for agent in AGENTS:
    render_agent_box(agent["id"], st.session_state.agent_states[agent["id"]], 
                     st.session_state.agent_times.get(agent["id"], 0))

# Start analysis
if start_button and uploaded_files:
    st.session_state.analyzing = True
    st.session_state.result = None
    
    # Reset agent states
    for agent in AGENTS:
        st.session_state.agent_states[agent["id"]] = "waiting"
        st.session_state.agent_times[agent["id"]] = 0
        render_agent_box(agent["id"], "waiting")
    
    # Prepare files
    files_data = []
    for file in uploaded_files:
        content = file.read()
        files_data.append({
            "filename": file.name,
            "content_base64": base64.b64encode(content).decode(),
        })
    
    # Run analysis
    with st.spinner("Starting analysis..."):
        success = asyncio.run(run_analysis(files_data, case_title))
    
    st.session_state.analyzing = False
    
    if success:
        st.balloons()
        st.success("🎉 Analysis complete!")

# ============ DISPLAY RESULTS ============

if st.session_state.result:
    result = st.session_state.result
    
    with results_placeholder.container():
        st.subheader("📊 Analysis Results")
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("📄 Documents", len(result.get("documents_summary", [])))
        col2.metric("🕐 Timeline Events", len(result.get("timeline", [])))
        col3.metric("⚔️ Contradictions", len(result.get("contradictions", [])))
        col4.metric("📋 Brief Length", f"{len(result.get('brief', ''))} chars")
        
        st.markdown("---")
        
        # Tabs
        tab1, tab2, tab3, tab4 = st.tabs(["📄 Documents", "🕐 Timeline", "⚔️ Contradictions", "📋 Case Brief"])
        
        with tab1:
            st.subheader("Document Summaries")
            for doc in result.get("documents_summary", []):
                with st.expander(f"📄 {doc.get('filename', 'Unknown')} — {doc.get('doc_type', 'Other')}"):
                    st.write(f"**Summary:** {doc.get('summary', 'N/A')}")
                    st.write(f"**Parties:** {', '.join(doc.get('parties', []))}")
                    st.write(f"**Key Facts:** {len(doc.get('key_facts', []))} extracted")
        
        with tab2:
            st.subheader("Case Timeline")
            for event in result.get("timeline", []):
                st.write(f"**{event.get('date', '?')} {event.get('time', '?')}** — {event.get('event', '?')}")
                st.caption(f"Source: {event.get('source_doc', '?')}")
        
        with tab3:
            st.subheader("⚔️ Contradictions Detected")
            contradictions = result.get("contradictions", [])
            
            if contradictions:
                for c in contradictions:
                    st.markdown(render_contradiction_card(c), unsafe_allow_html=True)
            else:
                st.info("No contradictions found.")
        
        with tab4:
            st.subheader("📋 Case Brief")
            brief = result.get("brief", "")
            
            if brief:
                st.markdown(brief)
                
                # Download button
                st.download_button(
                    label="⬇️ Download Brief",
                    data=brief,
                    file_name=f"{result.get('title', 'case')}_brief.md",
                    mime="text/markdown",
                )
            else:
                st.info("Brief not generated.")

# ============ FOOTER ============
st.markdown("---")
st.caption("⚖️ BriefCase AI — Multi-Agent Criminal Case Intelligence | Built with FastAPI + Gemini + Streamlit")