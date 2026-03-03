import streamlit as st
import requests
import os

API_BASE = "http://localhost:8000"

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PO Copilot 🤖",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem 2rem; border-radius: 12px;
        margin-bottom: 1.5rem; color: white;
    }
    .main-header h1 { margin: 0; font-size: 2rem; }
    .main-header p  { margin: 0.3rem 0 0; opacity: 0.85; }
    .capability-card {
        background: #f8f9ff; border-left: 4px solid #667eea;
        border-radius: 8px; padding: 0.8rem 1rem; margin-bottom: 0.8rem;
    }
    .capability-card h4 { margin: 0 0 0.3rem; color: #667eea; }
    .capability-card p  { margin: 0; font-size: 0.85rem; color: #555; }
    .judge-card {
        background: #074082; border: 1px solid #c3d9f7;
        border-radius: 10px; padding: 1rem 1.2rem; margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    api_key = st.text_input(
        "OpenAI API Key", type="password", placeholder="sk-...",
        value=os.environ.get("OPENAI_API_KEY", "")
    )

    st.markdown("---")
    st.markdown("### 🧠 Capabilities")
    st.markdown("""
    <div class="capability-card">
        <h4>📊 Feedback Analysis</h4>
        <p>Analyze client feedback to surface patterns and feature requests.</p>
    </div>
    <div class="capability-card">
        <h4>🎯 Feature Prioritization</h4>
        <p>Score features with RICE, categorize with MoSCoW.</p>
    </div>
    <div class="capability-card">
        <h4>📝 User Story Writing</h4>
        <p>INVEST-compliant stories with Gherkin ACs and story points.</p>
    </div>
    <div class="capability-card">
        <h4>⚖️ LLM-as-a-Judge</h4>
        <p>Click the evaluate button under any response to score its quality.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 💡 Quick Examples")

    examples = {
        "📧 Analyze client feedback": (
            """Please analyze this client feedback:

            Client: TechCorp (Enterprise)
            "We've been using your platform for 6 months. 
            The task management is great but there's no way to export reports to CSV. 
            Our managers need Excel every week. 
            Also, the mobile app crashes when we have more than 50 tasks. This is a showstopper."
            ---
            Client: StartupXYZ (SMB)
            "Love the product! Can you add dark mode? 
            Also SSO with Google would be amazing. 
            The Slack notifications are a bit spammy." """
        ),
        "🎯 Prioritize features": (
            "Prioritize these features:\n\n"
            "1. CSV/Excel export\n2. SSO (Google & Microsoft)\n3. Dark mode\n"
            "4. Mobile app crash fix\n5. Slack notification settings\n\n"
            "Context: B2B SaaS, 500 clients, 3 devs, Q2 planning"
        ),
        "📝 Write user story": (
            "Write user stories for:\n\n"
            "CSV/Excel export — Project managers need to export tasks to CSV and Excel "
            "for weekly reporting. They want to filter by date, project, and status."
        ),
        "🔄 Full workflow": (
            "I have a client email:\n\n"
            "\"We love PlanFlow but two things block our renewal: "
            "1/ No audit log — our compliance team needs to track who changed what. "
            "2/ Can't assign tasks to multiple people.\"\n\n"
            "Can you: (1) analyze this, (2) prioritize these features against SSO and dark mode, "
            "and (3) write the user story for the audit log?"
        ),
    }

    for label, prompt in examples.items():
        if st.button(label, key=f"ex_{label}"):
            st.session_state["pending_prompt"] = prompt

    st.markdown("---")
    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# ── Helper functions ──────────────────────────────────────────────────────────

def make_headers(key: str):
    return {"X-OpenAI-Api-Key": key, "Content-Type": "application/json"}


def render_judge(evaluation: dict):
    """Render the LLM-as-a-Judge result block."""
    icons = {"excellent": "🟢", "good": "🔵", "acceptable": "🟡", "needs_revision": "🔴"}
    verdict = evaluation["verdict"]
    score = evaluation["score"]

    st.markdown(f"""<div class="judge-card">
    <b>⚖️ LLM-as-a-Judge</b> &nbsp;
    {icons.get(verdict, '')} <b>{score}/10</b> — {verdict.replace('_', ' ').title()}<br>
    <small>{evaluation['reasoning']}</small>
    </div>""", unsafe_allow_html=True)

    if evaluation.get("improvements"):
        with st.expander("View improvement suggestions"):
            for tip in evaluation["improvements"]:
                st.markdown(f"🔧 {tip}")


def call_judge(user_msg: str, agent_response: str) -> dict:
    """Call the /judge endpoint and return the evaluation result."""
    r = requests.post(
        f"{API_BASE}/judge",
        headers=make_headers(api_key),
        json={"input_text": user_msg, "agent_output": agent_response},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()


# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🤖 PO Copilot</h1>
    <p>Your AI-powered Product Owner assistant — analyze feedback, prioritize features, write user stories.</p>
</div>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

if not api_key:
    st.info("👈 Enter your OpenAI API key in the sidebar to get started.")
    st.stop()

# Welcome message shown on first load
if not st.session_state.messages:
    with st.chat_message("assistant"):
        st.markdown("""
**Hi! I'm your PO Copilot 👋**

I can help you with:
- **📊 Analyze** client feedback to surface patterns and feature requests
- **🎯 Prioritize** features using RICE scoring and MoSCoW framework
- **📝 Write** user stories with acceptance criteria and story point estimates

Try one of the **quick examples** in the sidebar, or just type your request!
        """)

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        # Show judge result if the response was already evaluated
        if msg.get("evaluation"):
            render_judge(msg["evaluation"])

# ── Judge button — shown only under the latest assistant message ──────────────
msgs = st.session_state.messages
if msgs and msgs[-1]["role"] == "assistant" and not msgs[-1].get("evaluation"):
    if st.button("⚖️ Evaluate this response with LLM-as-a-Judge"):
        with st.spinner("Evaluating..."):
            try:
                # Find the last user message to use as context for the judge
                last_user = next(
                    (m["content"] for m in reversed(msgs[:-1]) if m["role"] == "user"),
                    ""
                )
                evaluation = call_judge(last_user, msgs[-1]["content"])
                st.session_state.messages[-1]["evaluation"] = evaluation
                st.rerun()
            except Exception as e:
                st.error(f"Judge error: {e}")

# ── Chat input ────────────────────────────────────────────────────────────────
pending = st.session_state.pop("pending_prompt", None)
user_input = st.chat_input("Ask PO Copilot anything...")
prompt = pending or user_input

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                r = requests.post(
                    f"{API_BASE}/chat",
                    headers=make_headers(api_key),
                    json={"message": prompt},
                    timeout=90,
                )
                r.raise_for_status()
                response = r.json().get("response", "")
            except requests.exceptions.ConnectionError:
                response = "⚠️ API not available. Run: `uvicorn main:app --reload`"
            except Exception as e:
                response = f"⚠️ Error: {e}"

        st.markdown(response)

    # Save message with empty evaluation — will be filled when judge button is clicked
    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "evaluation": None,
    })
    st.rerun()
