"""Page: Global Partner Intelligence Agent"""
import streamlit as st
import requests
import time
from datetime import datetime
import pytz
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

st.set_page_config(page_title="Partner Intel - Apex", page_icon="🤝", layout="wide")
BACKEND_URL = "http://localhost:8000"
RIYADH_TZ   = pytz.timezone("Asia/Riyadh")
ACCENT      = "#8B5CF6"   # violet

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
.stButton > button { background: #8B5CF6 !important; color: #FFFFFF !important; border: none !important; border-radius: 10px !important; font-weight: 600 !important; font-size: 14px !important; padding: 10px 20px !important; box-shadow: 0 2px 8px rgba(139,92,246,0.30) !important; }
.stButton > button:hover { background: #7C3AED !important; }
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
    if "48h" in u:   return "🔴 Contact within 48h"
    if "week" in u:  return "🟡 This week"
    return "🟢 Monitor"

def health_label(h):
    h = (h or "").lower()
    if "grow" in h:     return "Growing"
    if "at risk" in h:  return "At Risk"
    if "declin" in h:   return "Declining"
    return "Stable"

def severity_icon(s):
    return {"high": "🔴", "medium": "🟡", "low": "🟢"}.get((s or "").lower(), "🟡")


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
<div style="background:linear-gradient(135deg,#F5F3FF,#EDE9FE);border:1px solid #DDD6FE;border-radius:20px;padding:28px 32px;margin-bottom:24px;border-left:5px solid {ACCENT};">
    <div style="font-size:11px;font-weight:700;color:{ACCENT};text-transform:uppercase;letter-spacing:2px;margin-bottom:6px;">Layer 1  ·  Intelligence Agent</div>
    <h1 style="font-size:28px;font-weight:800;color:#0F172A;margin:0 0 6px;">Partner Intelligence</h1>
    <p style="color:#4C1D95;font-size:14px;margin:0;">Tracks global AI companies — funding rounds, GCC expansions, competitive threats, partner health scores.</p>
</div>
""", unsafe_allow_html=True)

col_run, col_refresh = st.columns([5, 1])
with col_run:
    run_clicked = st.button("▶  Run Partner Intelligence Now", use_container_width=True)
with col_refresh:
    if st.button("↻ Refresh"): st.rerun()

if run_clicked:
    result = api_post("/api/agents/partner/run")
    if "error" in result:
        st.error(result["error"])
    else:
        run_id   = result.get("run_id")
        progress = st.progress(0, text="Scanning global AI partner signals...")
        status_r = None
        for i in range(90):
            time.sleep(2)
            progress.progress(min(i / 45, 0.99), text="Scanning global AI partner signals...")
            status_r = api_get(f"/api/agents/partner/run/{run_id}")
            if status_r and status_r.get("status") in ("completed", "failed"):
                break
        progress.empty()
        if status_r and status_r.get("status") == "completed":
            st.success("Partner intelligence ready!")
            st.rerun()
        else:
            st.warning("Still running — refresh shortly.")

latest = api_get("/api/agents/partner/latest")
if not latest or not latest.get("output"):
    st.info("No partner report yet. Click **Run Partner Intelligence Now** to scan global AI companies.")
    st.stop()

out          = latest["output"]
completed_at = fmt_time(latest.get("completed_at"))
duration     = latest.get("duration_seconds")
dur_str      = f"  ·  {duration:.0f}s" if duration else ""
st.caption(f"Generated {completed_at}{dur_str}")
st.divider()

if out.get("executive_summary"):
    st.subheader("Partner Landscape Summary")
    st.info(out["executive_summary"])

kpis = out.get("weekly_kpis", {})
k1, k2, k3, k4 = st.columns(4)
k1.metric("Companies Tracked",   kpis.get("companies_tracked", 0))
k2.metric("Opportunities Found", kpis.get("new_opportunities_found", 0))
k3.metric("Contact Within 48h",  kpis.get("high_urgency_contacts", 0))
k4.metric("Threats Flagged",     kpis.get("competitive_threats_flagged", 0))

st.divider()

flags = out.get("opportunity_flags", [])
if flags:
    st.subheader("Opportunity Flags — Contact Now")
    for f in flags:
        funding  = f.get("funding_amount", "")
        stage    = f.get("stage", "")
        fund_str = ""
        if funding and funding not in ("N/A", ""):
            fund_str = funding
            if stage: fund_str = f"{funding} ({stage})"
        elif stage:
            fund_str = f"Stage: {stage}"

        with st.container(border=True):
            st.markdown(f'<div style="height:3px;background:{ACCENT};border-radius:3px;margin-bottom:10px;"></div>', unsafe_allow_html=True)
            col_a, col_b = st.columns([6, 2])
            with col_a:
                st.markdown(f"**{f.get('company','')}**")
                st.caption(f.get("event", ""))
                st.caption(f"Saudi relevance: {f.get('saudi_relevance','')}")
                st.success(f"Action: {f.get('recommended_action','')}")
            with col_b:
                st.caption(urgency_label(f.get("urgency", "")))
                if fund_str:
                    st.caption(fund_str)
                st.caption(f.get("source", ""))

st.divider()
col_left, col_right = st.columns(2)

with col_left:
    health_scores = out.get("partner_health_scores", [])
    if health_scores:
        st.subheader("Partner Health Scores")
        for h in health_scores:
            h_lbl = health_label(h.get("health", "Stable"))
            status_icon = {"Growing": "🟢", "Stable": "🔵", "At Risk": "🟡", "Declining": "🔴"}.get(h_lbl, "⚪")
            with st.container(border=True):
                st.markdown(f"**{h.get('partner_category','')}**  —  {status_icon} {h_lbl}")
                st.caption(h.get("key_signal", ""))
                st.caption(f"Action: {h.get('action_for_apex','')}")

with col_right:
    threats = out.get("competitive_threats", [])
    if threats:
        st.subheader("Competitive Threats")
        for t in threats:
            s_icon = severity_icon(t.get("severity", "medium"))
            with st.container(border=True):
                st.markdown(f"**{s_icon} {t.get('company','')}**")
                st.caption(f"Type: {t.get('threat_type','')}")
                st.caption(t.get("evidence", ""))
                st.error(f"Response: {t.get('recommended_response','')}")

trends = out.get("sector_investment_trends", [])
if trends:
    st.divider()
    st.subheader("AI Investment Trends")
    trend_cols = st.columns(min(len(trends), 4))
    for i, t in enumerate(trends):
        companies = t.get("leading_companies", [])
        co_str    = ", ".join(companies[:3]) if companies else ""
        with trend_cols[i % 4]:
            with st.container(border=True):
                st.markdown(f"**{t.get('sector','')}**")
                st.caption(t.get("trend", ""))
                if co_str:
                    st.caption(f"Leaders: {co_str}")
                st.caption(f"Apex angle: {t.get('apex_angle','')}")

with st.expander("View Raw JSON Output"):
    st.json(out)
