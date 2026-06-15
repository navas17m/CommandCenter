"""Page: CEO Intelligence Agent"""
import streamlit as st
import requests
import time
from datetime import datetime
import pytz
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

st.set_page_config(page_title="CEO Intelligence - Apex", page_icon="🧠", layout="wide")
BACKEND_URL = "http://localhost:8000"
RIYADH_TZ   = pytz.timezone("Asia/Riyadh")
ACCENT      = "#F59E0B"   # amber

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
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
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
.stButton > button { background: #F59E0B !important; color: #FFFFFF !important; border: none !important; border-radius: 10px !important; font-weight: 600 !important; font-size: 14px !important; padding: 10px 20px !important; box-shadow: 0 2px 8px rgba(245,158,11,0.30) !important; }
.stButton > button:hover { background: #D97706 !important; }
h1 { color: #0F172A !important; font-weight: 800 !important; }
h2, h3 { color: #1E293B !important; font-weight: 700 !important; }
p, span { color: #334155 !important; }
hr { border-color: #E2E8F0 !important; margin: 20px 0 !important; }
.stCaption, [data-testid="stCaptionContainer"] p { color: #64748B !important; font-size: 12px !important; }
details { background: #FFFFFF !important; border: 1px solid #E2E8F0 !important; border-radius: 12px !important; }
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
        r = requests.post(f"{BACKEND_URL}{path}", json=data, timeout=60)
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

def urgency_label(u):
    u = (u or "").lower()
    if "immediate" in u or "today" in u or "24h" in u: return "🔴 Urgent"
    if "week" in u: return "🟡 This week"
    return "🟢 Monitor"

def impact_label(i):
    i = (i or "").lower()
    if "high" in i: return "High Impact"
    if "medium" in i: return "Medium Impact"
    return "Low Impact"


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


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="background:linear-gradient(135deg,#FFFBEB,#FEF3C7);border:1px solid #FDE68A;border-radius:20px;padding:28px 32px;margin-bottom:24px;border-left:5px solid {ACCENT};">
    <div style="font-size:11px;font-weight:700;color:{ACCENT};text-transform:uppercase;letter-spacing:2px;margin-bottom:6px;">Layer 0  ·  Intelligence Agent</div>
    <h1 style="font-size:28px;font-weight:800;color:#0F172A;margin:0 0 6px;">CEO Intelligence</h1>
    <p style="color:#78350F;font-size:14px;margin:0;">Farouk's daily operating brain — priorities ranked by revenue impact, stalled deals, market signals, hidden opportunity.</p>
</div>
""", unsafe_allow_html=True)

col_run, col_refresh = st.columns([5, 1])
with col_run:
    run_clicked = st.button("▶  Run CEO Brief Now", use_container_width=True)
with col_refresh:
    if st.button("↻ Refresh"): st.rerun()

if run_clicked:
    result = api_post("/api/agents/ceo/run")
    if "error" in result:
        st.error(result["error"])
    else:
        run_id   = result.get("run_id")
        progress = st.progress(0, text="Agent is thinking...")
        status_r = None
        for i in range(90):
            time.sleep(2)
            progress.progress(min(i / 45, 0.99), text="Agent is thinking...")
            status_r = api_get(f"/api/agents/ceo/run/{run_id}")
            if status_r and status_r.get("status") in ("completed", "failed"):
                break
        progress.empty()
        if status_r and status_r.get("status") == "completed":
            st.success("Brief ready!")
            st.rerun()
        else:
            st.warning("Agent still running — refresh shortly.")

latest = api_get("/api/agents/ceo/latest")
if not latest or not latest.get("output"):
    st.info("No CEO brief yet. Click **Run CEO Brief Now** to generate Farouk's morning report.")
    st.stop()

out          = latest["output"]
completed_at = fmt_time(latest.get("completed_at"))
duration     = latest.get("duration_seconds")
dur_str      = f"  ·  {duration:.0f}s" if duration else ""
st.caption(f"Generated {completed_at}{dur_str}")
st.divider()

if out.get("executive_summary"):
    st.subheader("Executive Summary")
    st.info(out["executive_summary"])

kpis = out.get("kpi_status", {})
k1, k2, k3 = st.columns(3)
k1.metric("Brief On Time",     "Yes" if kpis.get("brief_on_time") else "No")
k2.metric("Missed Follow-ups", kpis.get("missed_followups", 0))
k3.metric("Signals Processed", kpis.get("signals_processed", 0))

st.divider()

priorities = out.get("top_3_priorities", [])
if priorities:
    st.subheader("Top 3 Priority Actions Today")
    for p in priorities:
        with st.container(border=True):
            st.markdown(f'<div style="height:3px;background:{ACCENT};border-radius:3px;margin-bottom:12px;"></div>', unsafe_allow_html=True)
            col_rank, col_body = st.columns([1, 9])
            with col_rank:
                st.markdown(f'<div style="font-size:36px;font-weight:800;color:{ACCENT};line-height:1;">#{p.get("rank","")}</div>', unsafe_allow_html=True)
            with col_body:
                st.markdown(f"**{p.get('action','')}**")
                st.caption(p.get("rationale", ""))
                st.caption(f"{urgency_label(p.get('deadline',''))}  ·  {impact_label(p.get('revenue_impact',''))}  ·  {p.get('deadline','')}")

st.divider()

col_left, col_right = st.columns([3, 2])

with col_left:
    signals_list = out.get("market_signals", [])
    if signals_list:
        st.subheader("Market Signals")
        for s in signals_list:
            with st.container(border=True):
                st.markdown(f"**{s.get('signal','')}**")
                st.caption(s.get("implication", ""))
                src = s.get("source", "")
                urg = urgency_label(s.get("urgency", ""))
                st.caption(f"{urg}  ·  {src}")

with col_right:
    stalled = out.get("stalled_deals", [])
    if stalled:
        st.subheader("Stalled Deals")
        for d in stalled:
            risk = d.get("risk_level", "Medium")
            icon = "🔴" if risk == "High" else "🟡"
            with st.container(border=True):
                st.markdown(f"**{icon} {d.get('deal_name','')}**")
                st.caption(d.get("recommended_action", ""))
                days = d.get("days_stalled")
                st.caption(f"{risk} Risk{f'  ·  {days} days stalled' if days else ''}")

    risks = out.get("partner_risks", [])
    if risks:
        st.subheader("Partner Risks")
        for r in risks:
            with st.container(border=True):
                st.markdown(f"**{r.get('partner','')}**")
                st.caption(r.get("risk", ""))
                st.caption(f"Action: {r.get('recommended_action','')}")

st.divider()

opp = out.get("hidden_opportunity", {})
if opp:
    st.subheader("Hidden Opportunity")
    with st.container(border=True):
        st.markdown(f'<div style="height:3px;background:#10B981;border-radius:3px;margin-bottom:12px;"></div>', unsafe_allow_html=True)
        st.markdown(f"**{opp.get('opportunity','')}**")
        st.caption(opp.get("evidence", ""))
        st.success(f"First step: {opp.get('suggested_action','')}")

with st.expander("View Raw JSON Output"):
    st.json(out)
