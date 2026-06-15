"""Page: Settings"""
import streamlit as st
import requests
from datetime import datetime
import pytz
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

st.set_page_config(page_title="Settings - Apex", page_icon="⚙️", layout="wide")
BACKEND_URL = "http://localhost:8000"
RIYADH_TZ   = pytz.timezone("Asia/Riyadh")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
*, html, body { font-family: 'Inter', sans-serif !important; box-sizing: border-box; }
.stApp { background: #F1F5F9 !important; }
section[data-testid="stSidebar"] { background: #0F172A !important; }
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span { color: #CBD5E1 !important; }
section[data-testid="stSidebar"] a { color: #94A3B8 !important; text-decoration: none !important; }
section[data-testid="stSidebar"] a:hover { color: #FFFFFF !important; }
section[data-testid="stSidebar"] hr { border-color: #1E293B !important; }
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF !important; border: 1px solid #E2E8F0 !important;
    border-radius: 16px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06), 0 4px 16px rgba(0,0,0,0.04) !important;
}
div[data-testid="stMetric"] {
    background: #FFFFFF !important; border: 1px solid #E2E8F0 !important;
    border-radius: 14px !important; padding: 20px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
div[data-testid="stMetric"] label { color: #64748B !important; font-size: 11px !important; font-weight: 600 !important; text-transform: uppercase !important; letter-spacing: 0.05em !important; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: #0F172A !important; font-size: 28px !important; font-weight: 800 !important; }
.stButton > button { background: #4F46E5 !important; color: #FFFFFF !important; border: none !important; border-radius: 10px !important; font-weight: 600 !important; font-size: 14px !important; padding: 10px 20px !important; box-shadow: 0 2px 8px rgba(79,70,229,0.25) !important; }
.stButton > button:hover { background: #4338CA !important; }
h1 { color: #0F172A !important; font-weight: 800 !important; }
h2, h3 { color: #1E293B !important; font-weight: 700 !important; }
p, span { color: #334155 !important; }
hr { border-color: #E2E8F0 !important; margin: 20px 0 !important; }
.stCaption, [data-testid="stCaptionContainer"] p { color: #64748B !important; font-size: 12px !important; }
details { background: #FFFFFF !important; border: 1px solid #E2E8F0 !important; border-radius: 12px !important; }
.stSelectbox label, .stTextInput label { color: #1E293B !important; font-weight: 600 !important; }
.stDataFrame { border-radius: 12px !important; overflow: hidden !important; }
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


def api_get(path, default=None):
    try:
        r = requests.get(f"{BACKEND_URL}{path}", timeout=8)
        return r.json() if r.ok else default
    except Exception:
        return default

def api_post(path, data=None):
    try:
        r = requests.post(f"{BACKEND_URL}{path}", json=data, timeout=10)
        return r.json() if r.ok else {"error": r.text}
    except Exception as e:
        return {"error": str(e)}

def fmt_time(iso):
    if not iso: return "Never"
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.astimezone(RIYADH_TZ).strftime("%b %d, %H:%M AST")
    except Exception:
        return iso[:16]


with st.sidebar:
    st.markdown("""
    <div style="padding:8px 0 16px;">
        <div style="font-size:22px;font-weight:800;color:#FFFFFF;letter-spacing:-0.5px;">⚡ Apex AI</div>
        <div style="font-size:11px;color:#475569;letter-spacing:2px;text-transform:uppercase;margin-top:2px;">Command Center</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()
    st.markdown("<div style='font-size:11px;color:#475569;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;'>Navigation</div>", unsafe_allow_html=True)
    st.page_link("app.py",                         label="  Dashboard")
    st.page_link("pages/1_CEO_Command.py",          label="  CEO Intelligence")
    st.page_link("pages/2_Saudi_Market.py",         label="  Saudi Market")
    st.page_link("pages/3_Partner_Intelligence.py", label="  Partner Intel")
    st.page_link("pages/4_Settings.py",             label="  Settings")
    st.divider()
    st.markdown(f"<div style='font-size:12px;color:#475569;'>🕐 {datetime.now(RIYADH_TZ).strftime('%H:%M AST  ·  %a %b %d')}</div>", unsafe_allow_html=True)


st.markdown("""
<div style="margin-bottom:24px;">
    <div style="font-size:11px;font-weight:700;color:#4F46E5;text-transform:uppercase;letter-spacing:2px;margin-bottom:6px;">Configuration</div>
    <h1 style="font-size:28px;font-weight:800;color:#0F172A;margin:0 0 6px;">Settings</h1>
    <p style="color:#64748B;font-size:14px;margin:0;">API keys, agent schedules, and run history.</p>
</div>
""", unsafe_allow_html=True)

health = api_get("/api/health")
if not health:
    st.error("Backend is not reachable. Make sure it is running via start.bat")
else:
    col1, col2, col3 = st.columns(3)
    col1.metric("Backend",  "Online")
    col2.metric("Groq",     "Configured" if health.get("groq_configured") else "Missing key")
    col3.metric("Model",    health.get("model", "llama-3.3-70b-versatile"))

st.divider()

st.subheader("API Keys")
st.info(
    "Set API keys in the .env file in the apex_command_center folder. "
    "Restart the backend after changes.",
    icon="ℹ️"
)
env_path    = Path(__file__).parent.parent.parent / ".env"
env_ex_path = Path(__file__).parent.parent.parent / ".env.example"
with st.expander("View .env file"):
    if env_path.exists():
        st.code(env_path.read_text(), language="bash")
    elif env_ex_path.exists():
        st.info(".env not found. Showing .env.example:")
        st.code(env_ex_path.read_text(), language="bash")
    else:
        st.warning(".env file not found.")

st.divider()

st.subheader("Agent Schedules (UTC)")
st.info(
    "Cron is UTC.  **0 4 * * ***  = 7:00 AM Riyadh (AST = UTC+3)  |  **0 */6 * * ***  = Every 6 hours",
    icon="📅"
)

schedules = api_get("/api/schedules", default=[])
AGENT_COLORS  = {"ceo": "#F59E0B", "saudi_market": "#10B981", "partner": "#8B5CF6"}
AGENT_LABELS  = {"ceo": "CEO Intelligence Agent", "saudi_market": "Saudi Market Intelligence", "partner": "Global Partner Intelligence"}

for sched in (schedules or []):
    agent_id = sched.get("agent_id", "")
    label    = AGENT_LABELS.get(agent_id, agent_id)
    color    = AGENT_COLORS.get(agent_id, "#4F46E5")
    with st.container(border=True):
        st.markdown(f'<div style="height:3px;background:{color};border-radius:3px;margin-bottom:12px;"></div>', unsafe_allow_html=True)
        st.markdown(f"**{label}**")
        col_cron, col_next, col_btn = st.columns([3, 2, 1])
        with col_cron:
            new_cron = st.text_input("Cron (UTC)", value=sched.get("cron", ""), key=f"cron_{agent_id}", placeholder="0 4 * * *")
        with col_next:
            next_run = sched.get("next_run", "")
            next_str = fmt_time(next_run) if next_run else "Not scheduled"
            st.text_input("Next run (AST)", value=next_str, key=f"next_{agent_id}", disabled=True)
        with col_btn:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Save", key=f"save_{agent_id}"):
                result = api_post(f"/api/schedules/{agent_id}", {"key": "cron", "value": new_cron})
                if result and "error" not in result:
                    st.success("Saved!")
                    st.rerun()
                else:
                    st.error(result.get("error", "Failed"))

st.divider()

st.subheader("Run History")
AGENT_OPTIONS = {"CEO Intelligence": "ceo", "Saudi Market": "saudi_market", "Partner Intel": "partner"}
choice   = st.selectbox("Select agent", list(AGENT_OPTIONS.keys()))
agent_id = AGENT_OPTIONS[choice]
history  = api_get(f"/api/agents/{agent_id}/history?limit=10", default=[])

if history:
    import pandas as pd
    rows = []
    for run in history:
        rows.append({
            "Run #":    run.get("id"),
            "Status":   (run.get("status") or "").upper(),
            "Trigger":  (run.get("triggered_by") or "").capitalize(),
            "Started":  fmt_time(run.get("started_at")),
            "Duration": f"{run.get('duration_seconds',0):.0f}s" if run.get("duration_seconds") else "--",
            "Error":    (run.get("error") or "")[:60] or "--",
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
else:
    st.info(f"No runs yet for {choice}.")

st.divider()
with st.expander("About Apex Command Center"):
    st.markdown("""
**Apex Command Center v1.0**

Three AI agents, one control plane:

- **CEO Intelligence Agent** (Layer 0) — Daily brief, priority actions, market signals
- **Saudi Market Intelligence** (Layer 1) — Tenders, enterprise signals, executive moves
- **Global Partner Intelligence** (Layer 1) — Funding rounds, GCC expansions, competitive threats

**Stack:** FastAPI · SQLite · APScheduler · Groq (Llama 3.3 70B) · Streamlit

**Data sources:** Arab News, Saudi Gazette, TechCrunch, VentureBeat, Crunchbase News + NewsAPI
    """)
