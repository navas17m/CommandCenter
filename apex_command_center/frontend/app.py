"""Apex Command Center - Main Dashboard"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import requests
from datetime import datetime
import pytz

st.set_page_config(page_title="Apex Command Center", page_icon="favicon.ico", layout="wide", initial_sidebar_state="expanded")

BACKEND_URL = "http://localhost:8000"
RIYADH_TZ   = pytz.timezone("Asia/Riyadh")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
*, html, body { font-family: 'Inter', sans-serif !important; box-sizing: border-box; }
.stApp { background: #F1F5F9 !important; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] { background: #0F172A !important; }
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span { color: #CBD5E1 !important; }
section[data-testid="stSidebar"] a { color: #94A3B8 !important; text-decoration: none !important; }
section[data-testid="stSidebar"] a:hover { color: #FFFFFF !important; }
section[data-testid="stSidebar"] hr { border-color: #1E293B !important; }

/* ── White cards ── */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 16px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06), 0 4px 16px rgba(0,0,0,0.04) !important;
}

/* ── Metrics ── */
div[data-testid="stMetric"] {
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 14px !important;
    padding: 20px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}
div[data-testid="stMetric"] label { color: #64748B !important; font-size: 11px !important; font-weight: 600 !important; text-transform: uppercase !important; letter-spacing: 0.05em !important; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: #0F172A !important; font-size: 30px !important; font-weight: 800 !important; line-height: 1.1 !important; }

/* ── Primary buttons ── */
.stButton > button {
    background: #4F46E5 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    padding: 10px 20px !important;
    letter-spacing: 0.01em !important;
    box-shadow: 0 2px 8px rgba(79,70,229,0.25) !important;
    transition: all 0.15s ease !important;
}
.stButton > button:hover { background: #4338CA !important; box-shadow: 0 4px 14px rgba(79,70,229,0.35) !important; }

/* ── Headings ── */
h1 { color: #0F172A !important; font-weight: 800 !important; }
h2, h3 { color: #1E293B !important; font-weight: 700 !important; }
p, span { color: #334155 !important; }

/* ── Alert boxes ── */
div[data-testid="stAlert"] { border-radius: 12px !important; border-width: 1px !important; }

/* ── Dividers ── */
hr { border-color: #E2E8F0 !important; margin: 20px 0 !important; }

/* ── Caption / small text ── */
.stCaption, [data-testid="stCaptionContainer"] p { color: #64748B !important; font-size: 12px !important; }

/* ── Expander ── */
details { background: #FFFFFF !important; border: 1px solid #E2E8F0 !important; border-radius: 12px !important; }

/* ── Info box colour override ── */
div[data-testid="stAlert"][data-baseweb="notification"] { background: #EEF2FF !important; border-color: #C7D2FE !important; }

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
        r = requests.post(f"{BACKEND_URL}{path}", json=data, timeout=30)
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

def status_chip(s):
    chips = {"completed": "🟢 Ready", "running": "🔵 Running", "failed": "🔴 Failed"}
    return chips.get(s or "", "⚪ Idle")


# ── Sidebar ───────────────────────────────────────────────────────────────────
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

    health = api_get("/api/health")
    if health:
        st.markdown("<div style='font-size:11px;color:#475569;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>System Status</div>", unsafe_allow_html=True)
        be_dot = "🟢" if health else "🔴"
        gq_dot = "🟢" if health.get("groq_configured") else "🟡"
        st.markdown(f"<div style='font-size:13px;color:#94A3B8;margin-bottom:4px;'>{be_dot} Backend online</div>", unsafe_allow_html=True)
        st.markdown(f"<div style='font-size:13px;color:#94A3B8;margin-bottom:4px;'>{gq_dot} Groq {'connected' if health.get('groq_configured') else 'key missing'}</div>", unsafe_allow_html=True)
    else:
        st.error("Backend offline")

    st.divider()
    riyadh_now = datetime.now(RIYADH_TZ)
    st.markdown(f"<div style='font-size:12px;color:#475569;'>🕐 {riyadh_now.strftime('%H:%M AST  ·  %a %b %d')}</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Refresh Dashboard", use_container_width=True):
        st.rerun()


# ── Header ────────────────────────────────────────────────────────────────────
riyadh_now = datetime.now(RIYADH_TZ)
st.markdown(f"""
<div style="margin-bottom:24px;">
    <h1 style="font-size:32px;font-weight:800;color:#0F172A;margin-bottom:4px;">Command Center</h1>
    <p style="color:#64748B;font-size:14px;margin:0;">Apex AI  ·  Riyadh  ·  {riyadh_now.strftime('%A, %B %d, %Y')}</p>
</div>
""", unsafe_allow_html=True)

# ── Data ──────────────────────────────────────────────────────────────────────
statuses  = api_get("/api/agents/status", default=[])
alerts    = api_get("/api/alerts?limit=30", default=[])
schedules = api_get("/api/schedules", default=[])

unread_alerts = [a for a in alerts if not a.get("read")]
total_unread  = len(unread_alerts)
high_alerts   = sum(1 for a in unread_alerts if a.get("severity") == "high")
agents_ready  = sum(1 for s in statuses if s.get("last_status") == "completed")

# ── KPI Row ───────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
k1.metric("Active Agents",   str(len(statuses)),  help="All configured agents")
k2.metric("Unread Alerts",   str(total_unread),   help=f"{high_alerts} high priority")
k3.metric("Reports Ready",   str(agents_ready),   help="Completed at least once")
k4.metric("Riyadh Time",     riyadh_now.strftime("%H:%M"))

st.divider()

# ── Agent Cards ───────────────────────────────────────────────────────────────
AGENT_META = {
    "ceo":          ("#F59E0B", "CEO Intelligence",     "Layer 0  ·  Farouk's daily brief",          "pages/1_CEO_Command.py"),
    "saudi_market": ("#10B981", "Saudi Market Intel",   "Layer 1  ·  Enterprise AI landscape",       "pages/2_Saudi_Market.py"),
    "partner":      ("#8B5CF6", "Partner Intelligence", "Layer 1  ·  Global AI company tracking",    "pages/3_Partner_Intelligence.py"),
}

st.markdown("### Agent Control Panel")
cols = st.columns(3)

for idx, status in enumerate(statuses):
    agent_id    = status["agent_id"]
    color, name, subtitle, page = AGENT_META.get(agent_id, ("#4F46E5", agent_id, "", ""))
    last_run    = fmt_time(status.get("last_run"))
    last_status = status.get("last_status")
    unread      = status.get("unread_alerts", 0)
    runs_today  = status.get("run_count_today", 0)

    with cols[idx]:
        with st.container(border=True):
            st.markdown(f'<div style="height:4px;background:{color};border-radius:4px;margin-bottom:14px;"></div>', unsafe_allow_html=True)
            st.markdown(f"**{name}**")
            st.caption(subtitle)
            st.markdown("---")
            st.markdown(f"**Status** &nbsp; {status_chip(last_status)}")
            st.markdown(f"**Last run** &nbsp; {last_run}")
            st.markdown(f"**Runs today** &nbsp; {runs_today}")
            if unread:
                st.warning(f"{unread} unread alert{'s' if unread > 1 else ''}", icon="🔔")
            st.markdown("<br>", unsafe_allow_html=True)
            b1, b2 = st.columns(2)
            with b1:
                if st.button("▶ Run", key=f"run_{agent_id}", use_container_width=True):
                    result = api_post(f"/api/agents/{agent_id}/run")
                    if "error" in result:
                        st.error(result["error"])
                    else:
                        st.success(f"Started — run #{result.get('run_id')}")
                        st.rerun()
            with b2:
                if page:
                    st.page_link(page, label="View Report")

st.divider()

# ── Alerts + Schedule ─────────────────────────────────────────────────────────
col_a, col_s = st.columns([3, 2])

SEV_ICON  = {"high": "🔴", "medium": "🟡", "low": "🟢"}
AGENT_LBL = {"ceo": "CEO", "saudi_market": "Saudi Market", "partner": "Partner"}

with col_a:
    st.markdown("### Latest Alerts")
    if not unread_alerts:
        st.success("All clear — no unread alerts. Run an agent to generate intelligence.", icon="✅")
    else:
        for alert in unread_alerts[:8]:
            sev   = alert.get("severity", "medium")
            icon  = SEV_ICON.get(sev, "●")
            agent = AGENT_LBL.get(alert.get("agent_id"), "")
            with st.container(border=True):
                st.markdown(f"**{icon}  {alert.get('title','')}**")
                st.caption(alert.get("body", "")[:180])
                st.caption(f"{sev.upper()}  ·  {agent}  ·  {fmt_time(alert.get('created_at'))}")
        if st.button("Mark All Read", use_container_width=False):
            api_post("/api/alerts/read-all")
            st.rerun()

with col_s:
    st.markdown("### Schedule")
    SCHED_LBL = {"ceo": "CEO Intel", "saudi_market": "Saudi Market", "partner": "Partner Intel"}
    if schedules:
        for sched in schedules:
            aid      = sched.get("agent_id", "")
            color    = AGENT_META.get(aid, ("#4F46E5","","",""))[0]
            next_run = fmt_time(sched.get("next_run")) if sched.get("next_run") else "Not scheduled"
            enabled  = sched.get("enabled", False)
            with st.container(border=True):
                st.markdown(f'<div style="height:3px;background:{color};border-radius:3px;margin-bottom:10px;"></div>', unsafe_allow_html=True)
                st.markdown(f"**{SCHED_LBL.get(aid, aid)}**")
                st.caption(f"Cron: `{sched.get('cron','')}`")
                st.caption(f"Next run: {next_run}")
                dot = "🟢 Active" if enabled else "⚪ Inactive"
                st.caption(dot)
    else:
        st.info("Could not load schedules.")
