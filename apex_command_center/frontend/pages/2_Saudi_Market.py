"""Page: Saudi Market Intelligence Agent"""
import streamlit as st
import requests
import time
from datetime import datetime
import pytz
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

st.set_page_config(page_title="Saudi Market - Apex", page_icon="🌍", layout="wide")
BACKEND_URL = "http://localhost:8000"
RIYADH_TZ   = pytz.timezone("Asia/Riyadh")
ACCENT      = "#10B981"   # emerald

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
.stButton > button { background: #10B981 !important; color: #FFFFFF !important; border: none !important; border-radius: 10px !important; font-weight: 600 !important; font-size: 14px !important; padding: 10px 20px !important; box-shadow: 0 2px 8px rgba(16,185,129,0.30) !important; }
.stButton > button:hover { background: #059669 !important; }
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
    if "immediate" in u: return "🔴 Immediate"
    if "high" in u:      return "🟠 High"
    if "medium" in u or "month" in u: return "🟡 Medium"
    return "🟢 Monitor"

def momentum_label(m):
    m = (m or "").lower()
    if "accelerat" in m: return "↑ Accelerating"
    if "slow" in m or "declin" in m: return "↓ Slowing"
    return "→ Stable"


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
<div style="background:linear-gradient(135deg,#ECFDF5,#D1FAE5);border:1px solid #A7F3D0;border-radius:20px;padding:28px 32px;margin-bottom:24px;border-left:5px solid {ACCENT};">
    <div style="font-size:11px;font-weight:700;color:{ACCENT};text-transform:uppercase;letter-spacing:2px;margin-bottom:6px;">Layer 1  ·  Intelligence Agent</div>
    <h1 style="font-size:28px;font-weight:800;color:#0F172A;margin:0 0 6px;">Saudi Market Intelligence</h1>
    <p style="color:#065F46;font-size:14px;margin:0;">Monitors the Saudi enterprise AI landscape — Etimad/Nafi tenders, SDAIA/NCA/ZATCA announcements, Vision 2030, sector momentum.</p>
</div>
""", unsafe_allow_html=True)

col_run, col_refresh = st.columns([5, 1])
with col_run:
    run_clicked = st.button("▶  Run Saudi Market Intelligence Now", use_container_width=True)
with col_refresh:
    if st.button("↻ Refresh"): st.rerun()

if run_clicked:
    result = api_post("/api/agents/saudi_market/run")
    if "error" in result:
        st.error(result["error"])
    else:
        run_id   = result.get("run_id")
        progress = st.progress(0, text="Scanning Saudi market signals...")
        status_r = None
        for i in range(90):
            time.sleep(2)
            progress.progress(min(i / 45, 0.99), text="Scanning Saudi market signals...")
            status_r = api_get(f"/api/agents/saudi_market/run/{run_id}")
            if status_r and status_r.get("status") in ("completed", "failed"):
                break
        progress.empty()
        if status_r and status_r.get("status") == "completed":
            st.success("Report ready!")
            st.rerun()
        else:
            st.warning("Still running — refresh shortly.")

latest = api_get("/api/agents/saudi_market/latest")
if not latest or not latest.get("output"):
    st.info("No market report yet. Click **Run Saudi Market Intelligence Now** to scan the landscape.")
    st.stop()

out          = latest["output"]
completed_at = fmt_time(latest.get("completed_at"))
duration     = latest.get("duration_seconds")
dur_str      = f"  ·  {duration:.0f}s" if duration else ""
st.caption(f"Generated {completed_at}{dur_str}")
st.divider()

if out.get("executive_summary"):
    st.subheader("Market Summary")
    st.info(out["executive_summary"])

kpis = out.get("weekly_kpis", {})
k1, k2, k3, k4 = st.columns(4)
k1.metric("Actionable Signals", kpis.get("actionable_signals_found", 0))
k2.metric("High Urgency",       kpis.get("high_urgency_signals", 0))
k3.metric("Tender Alerts",      kpis.get("tender_alerts_found", 0))
k4.metric("Sectors Covered",    len(kpis.get("sectors_covered", [])))

st.divider()

signals = out.get("enterprise_signals", [])
if signals:
    st.subheader("Enterprise AI Signals")
    for s in signals:
        with st.container(border=True):
            st.markdown(f'<div style="height:3px;background:{ACCENT};border-radius:3px;margin-bottom:10px;"></div>', unsafe_allow_html=True)
            col_a, col_b = st.columns([6, 2])
            with col_a:
                st.markdown(f"**{s.get('signal','')}**")
                st.caption(f"Implication: {s.get('implication_for_apex','')}")
                st.success(f"Action: {s.get('action_required','')}")
            with col_b:
                st.markdown(f"**{s.get('sector','')}**")
                st.caption(urgency_label(s.get("urgency", "")))
                st.caption(s.get("source", ""))

st.divider()
col_left, col_right = st.columns([3, 2])

with col_left:
    tenders = out.get("tender_alerts", [])
    st.subheader("Tender & Procurement Alerts")
    if tenders:
        for t in tenders:
            with st.container(border=True):
                st.markdown(f"**{t.get('tender_title','')}**")
                entity   = t.get("issuing_entity", "")
                value    = t.get("estimated_value", "TBC")
                st.caption(f"{entity}  ·  Value: {value}")
                st.caption(t.get("relevance_to_apex", ""))
                st.success(f"Action: {t.get('action','')}")
                source   = t.get("source", "")
                deadline = t.get("deadline", "")
                dl_str   = f"  ·  Deadline: {deadline}" if deadline else ""
                st.caption(f"{source}{dl_str}")
    else:
        st.info("No tender alerts in this scan.")

with col_right:
    momentum_list = out.get("sector_momentum", [])
    if momentum_list:
        st.subheader("Sector Momentum")
        for m in momentum_list:
            mo_lbl = momentum_label(m.get("momentum", "Stable"))
            with st.container(border=True):
                st.markdown(f"**{m.get('sector','')}**  —  {mo_lbl}")
                st.caption(m.get("key_driver", ""))
                st.caption(f"Opportunity: {m.get('apex_opportunity','')}")

    exec_moves = out.get("executive_moves", [])
    if exec_moves:
        st.divider()
        st.subheader("Executive Moves")
        for e in exec_moves:
            with st.container(border=True):
                st.markdown(f"**{e.get('executive','')}**")
                st.caption(e.get("company", ""))
                st.caption(e.get("move", ""))
                st.caption(f"Outreach: {e.get('suggested_outreach','')}")

with st.expander("View Raw JSON Output"):
    st.json(out)
