"""
Apex Command Center — Streamlit Cloud Entry Point
Calls agents directly (no FastAPI needed) and stores results in SQLite.
"""
import sys, json, time
from pathlib import Path
from datetime import datetime, timezone

ROOT    = Path(__file__).parent
BACKEND = ROOT / "apex_command_center" / "backend"
sys.path.insert(0, str(ROOT / "apex_command_center"))
sys.path.insert(0, str(BACKEND))

import streamlit as st

st.set_page_config(
    page_title="Apex Command Center",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
*, html, body { font-family: 'Inter', sans-serif !important; }
.stApp { background: #F1F5F9 !important; }
section[data-testid="stSidebar"] { background: #0F172A !important; }
section[data-testid="stSidebar"] * { color: #94A3B8 !important; }
section[data-testid="stSidebar"] hr { border-color: #1E293B !important; }
div[data-testid="stMetric"] {
    background: #FFFFFF !important; border: 1px solid #E2E8F0 !important;
    border-radius: 14px !important; padding: 20px !important;
}
div[data-testid="stMetric"] label {
    color: #64748B !important; font-size: 10px !important;
    font-weight: 700 !important; text-transform: uppercase !important;
    letter-spacing: .08em !important;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #0F172A !important; font-size: 28px !important; font-weight: 800 !important;
}
.stButton > button {
    background: #4F46E5 !important; color: #fff !important;
    border: none !important; border-radius: 10px !important;
    font-weight: 600 !important; font-size: 14px !important;
    box-shadow: 0 2px 8px rgba(79,70,229,.25) !important;
}
.stButton > button:hover { background: #4338CA !important; }
h1 { color: #0F172A !important; font-weight: 800 !important; }
h2, h3 { color: #1E293B !important; font-weight: 700 !important; }
hr { border-color: #E2E8F0 !important; margin: 20px 0 !important; }
.stCaption, [data-testid="stCaptionContainer"] p { color: #64748B !important; font-size: 12px !important; }
#MainMenu, footer, header { visibility: hidden; }

/* ── Login page: dark card styling for Streamlit form elements ── */
.login-page .stApp { background: #0F172A !important; }

/* Dark background for the whole app when showing login */
body[data-login="true"] .stApp { background: #0F172A !important; }

/* Style the form container on login */
[data-testid="stForm"] {
    background: #1E293B !important;
    border: 1px solid #334155 !important;
    border-radius: 24px !important;
    padding: 32px 36px !important;
    box-shadow: 0 25px 60px rgba(0,0,0,.4) !important;
}

/* Input labels */
[data-testid="stForm"] label,
[data-testid="stForm"] .stTextInput label p {
    color: #94A3B8 !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    letter-spacing: .03em !important;
}

/* Input fields */
[data-testid="stForm"] input[type="text"],
[data-testid="stForm"] input[type="email"],
[data-testid="stForm"] input[type="password"] {
    background: #0F172A !important;
    border: 1px solid #334155 !important;
    border-radius: 10px !important;
    color: #F1F5F9 !important;
    font-size: 14px !important;
    padding: 12px 14px !important;
}
[data-testid="stForm"] input[type="text"]:focus,
[data-testid="stForm"] input[type="email"]:focus,
[data-testid="stForm"] input[type="password"]:focus {
    border-color: #4F46E5 !important;
    box-shadow: 0 0 0 3px rgba(79,70,229,.2) !important;
}
[data-testid="stForm"] input::placeholder { color: #475569 !important; }

/* Submit button inside form */
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button {
    background: linear-gradient(135deg, #4F46E5, #6D28D9) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    padding: 13px !important;
    width: 100% !important;
    box-shadow: 0 4px 16px rgba(79,70,229,.4) !important;
    margin-top: 4px !important;
}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button:hover {
    background: linear-gradient(135deg, #4338CA, #5B21B6) !important;
    box-shadow: 0 6px 24px rgba(79,70,229,.5) !important;
}

/* Error alert on login */
[data-testid="stForm"] [data-testid="stAlert"] {
    background: #450a0a !important;
    border: 1px solid #7f1d1d !important;
    border-radius: 10px !important;
    color: #fca5a5 !important;
}

/* Password show/hide toggle button */
[data-testid="stForm"] button[kind="secondary"] {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #475569 !important;
}
</style>
""", unsafe_allow_html=True)

try:
    import pytz
    RIYADH = pytz.timezone("Asia/Riyadh")
    def now_riyadh():
        return datetime.now(RIYADH)
    def fmt_dt(dt):
        if not dt: return "Never"
        try:
            if isinstance(dt, str):
                dt = datetime.fromisoformat(dt.replace("Z", "+00:00"))
            return dt.astimezone(RIYADH).strftime("%b %d, %H:%M AST")
        except Exception:
            return str(dt)[:16]
except ImportError:
    def now_riyadh():
        return datetime.utcnow()
    def fmt_dt(dt):
        if not dt: return "Never"
        try:
            return str(dt)[:16]
        except Exception:
            return "Unknown"

USERS = {
    "admin@apexai.sa":   "Apex@2024",
    "navas17m@gmail.com": "Apex@2024",
}
AGENT_COLORS = {
    "ceo":          "#F59E0B",
    "saudi_market": "#10B981",
    "partner":      "#8B5CF6",
}

def hero(color, layer, title, desc_color, desc):
    bg = {"#F59E0B": "#FFFBEB", "#10B981": "#ECFDF5", "#8B5CF6": "#F5F3FF"}.get(color, "#EEF2FF")
    bd = {"#F59E0B": "#FDE68A", "#10B981": "#A7F3D0", "#8B5CF6": "#DDD6FE"}.get(color, "#C7D2FE")
    st.markdown(
        f'<div style="background:{bg};border:1px solid {bd};border-left:5px solid {color};'
        f'border-radius:20px;padding:26px 30px;margin-bottom:24px;">'
        f'<div style="font-size:11px;font-weight:700;color:{color};text-transform:uppercase;'
        f'letter-spacing:2px;margin-bottom:6px;">{layer}</div>'
        f'<h1 style="font-size:26px;margin:0 0 4px;">{title}</h1>'
        f'<p style="color:{desc_color};font-size:14px;margin:0;">{desc}</p>'
        f'</div>',
        unsafe_allow_html=True
    )

def accent_bar(color):
    st.markdown(
        f'<div style="height:3px;background:{color};border-radius:3px;margin-bottom:12px;"></div>',
        unsafe_allow_html=True
    )

def urg_icon(u):
    u = (u or "").lower()
    if any(x in u for x in ["immediate", "today", "48h"]): return "🔴"
    if any(x in u for x in ["week", "high"]):              return "🟡"
    return "🟢"

def sev_icon(s):
    return {"high": "🔴", "medium": "🟡", "low": "🟢"}.get((s or "").lower(), "🟡")

@st.cache_resource
def init_database():
    from database import init_db
    init_db()

init_database()

# ── Auth ───────────────────────────────────────────────────────────────────────
def show_login():
    # Make app background dark for login page
    st.markdown("""
    <style>
    .stApp { background: #0F172A !important; }
    /* Decorative radial glows */
    .stApp::before {
        content: '';
        position: fixed;
        width: 600px; height: 600px;
        background: radial-gradient(circle, rgba(79,70,229,.15) 0%, transparent 70%);
        top: -100px; left: -100px;
        pointer-events: none; z-index: 0;
    }
    /* Hide Streamlit column gap lines on login */
    [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] {
        gap: 0 !important;
    }
    /* Center the column */
    [data-testid="column"]:nth-child(2) { padding: 40px 0 !important; }
    </style>
    """, unsafe_allow_html=True)

    _, col, _ = st.columns([1, 1.4, 1])
    with col:
        # Logo header above the form card
        st.markdown("""
        <div style="text-align:center;margin-bottom:20px;margin-top:40px;">
            <div style="display:inline-flex;align-items:center;justify-content:center;
                        width:64px;height:64px;
                        background:linear-gradient(135deg,#4F46E5,#7C3AED);
                        border-radius:18px;font-size:28px;
                        box-shadow:0 8px 24px rgba(79,70,229,.4);margin-bottom:14px;">⚡</div>
            <div style="font-size:22px;font-weight:800;color:#fff;letter-spacing:-.5px;">Apex AI</div>
            <div style="font-size:11px;color:#475569;letter-spacing:2.5px;text-transform:uppercase;margin-top:3px;">Command Center</div>
            <div style="margin-top:18px;">
                <div style="font-size:20px;font-weight:700;color:#F1F5F9;">Welcome back</div>
                <div style="font-size:13px;color:#64748B;margin-top:4px;">Sign in to access your intelligence dashboard</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            email    = st.text_input("Email address", placeholder="you@apexai.sa")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            submitted = st.form_submit_button("Sign In", use_container_width=True)
            if submitted:
                if USERS.get(email.strip().lower()) == password:
                    st.session_state.auth = True
                    st.session_state.user = email.strip().lower()
                    st.rerun()
                else:
                    st.error("Incorrect email or password.")

        st.markdown(
            '<div style="text-align:center;margin-top:16px;font-size:12px;color:#334155;">'
            'Apex Command Center · Riyadh, KSA</div>',
            unsafe_allow_html=True
        )

if not st.session_state.get("auth"):
    show_login()
    st.stop()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        '<div style="padding:6px 0 18px;">'
        '<div style="font-size:20px;font-weight:800;color:#fff;letter-spacing:-.5px;">⚡ Apex AI</div>'
        '<div style="font-size:10px;color:#475569;letter-spacing:2px;text-transform:uppercase;">Command Center</div>'
        '</div>',
        unsafe_allow_html=True
    )
    st.divider()
    page = st.radio(
        "Navigation",
        ["📊 Dashboard", "🧠 CEO Intelligence", "🌍 Saudi Market", "🤝 Partner Intel", "⚙️ Settings"],
        label_visibility="collapsed",
    )
    st.divider()
    try:
        from config import GROQ_API_KEY
        gq = "🟢 Groq connected" if GROQ_API_KEY else "🟡 Groq key missing"
    except Exception:
        gq = "🔴 Config error"
    st.caption("🟢 Backend online")
    st.caption(gq)
    st.caption("🕐 " + now_riyadh().strftime("%H:%M AST · %a %b %d"))
    st.divider()
    st.caption("👤 " + st.session_state.get("user", ""))
    if st.button("⏻ Sign Out", use_container_width=True):
        st.session_state.auth = False
        st.rerun()

# ── Agent runner ───────────────────────────────────────────────────────────────
def run_agent(agent_id):
    from database import get_db, AgentRun
    from agents.ceo_agent          import run as run_ceo
    from agents.saudi_market_agent import run as run_saudi
    from agents.partner_agent      import run as run_partner

    runners = {"ceo": run_ceo, "saudi_market": run_saudi, "partner": run_partner}
    fn = runners.get(agent_id)
    if not fn:
        st.error("Unknown agent: " + agent_id)
        return

    db = next(get_db())
    run_rec = AgentRun(
        agent_id=agent_id, status="running",
        triggered_by="manual",
        started_at=datetime.now(timezone.utc),
    )
    db.add(run_rec); db.commit(); db.refresh(run_rec)
    t0 = time.time()

    try:
        output = fn()
        elapsed = time.time() - t0
        run_rec.status           = "completed"
        run_rec.output_json      = json.dumps(output)
        run_rec.completed_at     = datetime.now(timezone.utc)
        run_rec.duration_seconds = elapsed
        db.commit()
        st.success("✅ Report ready! (" + str(int(elapsed)) + "s)")
        st.rerun()
    except Exception as e:
        run_rec.status       = "failed"
        run_rec.error        = str(e)
        run_rec.completed_at = datetime.now(timezone.utc)
        db.commit()
        st.error("Agent failed: " + str(e))
    finally:
        db.close()

def latest_output(agent_id):
    from database import get_db, AgentRun
    db = next(get_db())
    try:
        rec = (db.query(AgentRun)
               .filter(AgentRun.agent_id == agent_id, AgentRun.status == "completed")
               .order_by(AgentRun.completed_at.desc()).first())
        if not rec: return None, None
        return json.loads(rec.output_json), rec
    finally:
        db.close()

def agent_history(agent_id, limit=10):
    from database import get_db, AgentRun
    db = next(get_db())
    try:
        return (db.query(AgentRun)
                .filter(AgentRun.agent_id == agent_id)
                .order_by(AgentRun.started_at.desc())
                .limit(limit).all())
    finally:
        db.close()

def clear_data():
    from database import get_db, AgentRun, Alert
    db = next(get_db())
    try:
        r = db.query(AgentRun).delete()
        a = db.query(Alert).delete()
        db.commit()
        return r, a
    finally:
        db.close()

# ══════════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
def page_dashboard():
    from database import get_db, AgentRun
    st.markdown(
        "<h1 style='font-size:30px;font-weight:800;margin-bottom:4px;'>Command Center</h1>"
        "<p style='color:#64748B;font-size:14px;'>Apex AI · Riyadh · "
        + now_riyadh().strftime("%A, %B %d, %Y") + "</p>",
        unsafe_allow_html=True
    )

    db = next(get_db())
    try:
        rows = {}
        for aid in ["ceo", "saudi_market", "partner"]:
            rows[aid] = (db.query(AgentRun).filter(AgentRun.agent_id == aid)
                         .order_by(AgentRun.started_at.desc()).first())
    finally:
        db.close()

    ready = sum(1 for r in rows.values() if r and r.status == "completed")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Active Agents",  "3")
    k2.metric("Reports Ready",  str(ready))
    k3.metric("Agents Online",  "3 / 3")
    k4.metric("Riyadh Time",    now_riyadh().strftime("%H:%M"))

    st.divider()
    st.markdown("### Agent Control Panel")
    c1, c2, c3 = st.columns(3)

    LABELS = {
        "ceo":          ("CEO Intelligence",     "Layer 0 · Farouk's daily brief"),
        "saudi_market": ("Saudi Market Intel",   "Layer 1 · Enterprise AI landscape"),
        "partner":      ("Partner Intelligence", "Layer 1 · Global AI tracking"),
    }

    for col, aid in zip([c1, c2, c3], ["ceo", "saudi_market", "partner"]):
        rec    = rows[aid]
        color  = AGENT_COLORS[aid]
        name, sub = LABELS[aid]
        status = rec.status if rec else "idle"
        chip   = {"completed": "🟢 Ready", "running": "🔵 Running", "failed": "🔴 Failed"}.get(status, "⚪ Idle")
        with col:
            with st.container(border=True):
                st.markdown(
                    '<div style="height:4px;background:' + color + ';border-radius:4px;margin-bottom:14px;"></div>',
                    unsafe_allow_html=True
                )
                st.markdown("**" + name + "**")
                st.caption(sub)
                st.markdown("---")
                st.markdown("**Status**   " + chip)
                st.markdown("**Last run**   " + fmt_dt(rec.completed_at if rec else None))
                if st.button("▶ Run", key="dash_run_" + aid, use_container_width=True):
                    with st.spinner("Running " + name + "…"):
                        run_agent(aid)

# ══════════════════════════════════════════════════════════════════════════════
# CEO
# ══════════════════════════════════════════════════════════════════════════════
def page_ceo():
    hero("#F59E0B", "Layer 0 · Intelligence Agent", "CEO Intelligence", "#78350F",
         "Farouk's daily operating brain — priorities ranked by revenue impact, stalled deals, market signals, hidden opportunity.")

    col_run, col_ref = st.columns([5, 1])
    with col_run:
        run_now = st.button("▶  Run CEO Brief Now", use_container_width=True, key="ceo_run")
    with col_ref:
        if st.button("↻", key="ceo_ref"): st.rerun()

    if run_now:
        with st.spinner("Running CEO Intelligence Agent (30–90 seconds)…"):
            run_agent("ceo")

    out, rec = latest_output("ceo")
    if not out:
        st.info("No CEO brief yet. Click **Run CEO Brief Now** to generate Farouk's morning report.")
        return

    dur = ("  ·  " + str(int(rec.duration_seconds)) + "s") if rec.duration_seconds else ""
    st.caption("Generated " + fmt_dt(rec.completed_at) + dur)
    st.divider()

    if out.get("executive_summary"):
        st.subheader("Executive Summary")
        st.info(out["executive_summary"])

    kpis = out.get("kpi_status", {})
    k1, k2, k3 = st.columns(3)
    k1.metric("Brief On Time",     "Yes ✅" if kpis.get("brief_on_time") else "No")
    k2.metric("Missed Follow-ups", kpis.get("missed_followups", 0))
    k3.metric("Signals Processed", kpis.get("signals_processed", 0))

    st.divider()
    prios = out.get("top_3_priorities", [])
    if prios:
        st.subheader("Top 3 Priority Actions Today")
        for p in prios:
            with st.container(border=True):
                accent_bar("#F59E0B")
                cr, cb = st.columns([1, 9])
                with cr:
                    rank_str = str(p.get("rank", ""))
                    st.markdown(
                        '<div style="font-size:40px;font-weight:800;color:#F59E0B;line-height:1">#' + rank_str + '</div>',
                        unsafe_allow_html=True
                    )
                with cb:
                    st.markdown("**" + p.get("action", "") + "**")
                    st.caption(p.get("rationale", ""))
                    deadline = p.get("deadline", "")
                    st.caption(urg_icon(deadline) + " " + deadline + "  ·  " + p.get("revenue_impact", ""))

    st.divider()
    cl, cr = st.columns([3, 2])
    with cl:
        sigs = out.get("market_signals", [])
        if sigs:
            st.subheader("Market Signals")
            for s in sigs:
                with st.container(border=True):
                    st.markdown("**" + s.get("signal", "") + "**")
                    st.caption(s.get("implication", ""))
                    urg = s.get("urgency", "")
                    st.caption(urg_icon(urg) + " " + urg + "  ·  " + s.get("source", ""))
    with cr:
        stalled = out.get("stalled_deals", [])
        if stalled:
            st.subheader("Stalled Deals")
            for d in stalled:
                risk = d.get("risk_level", "Medium")
                icon = "🔴" if risk == "High" else "🟡"
                days = d.get("days_stalled")
                days_str = ("  ·  " + str(days) + "d stalled") if days else ""
                with st.container(border=True):
                    st.markdown("**" + icon + " " + d.get("deal_name", "") + "**")
                    st.caption(d.get("recommended_action", ""))
                    st.caption(risk + " Risk" + days_str)
        risks = out.get("partner_risks", [])
        if risks:
            st.subheader("Partner Risks")
            for r in risks:
                with st.container(border=True):
                    st.markdown("**" + r.get("partner", "") + "**")
                    st.caption(r.get("risk", ""))
                    st.caption("Action: " + r.get("recommended_action", ""))

    opp = out.get("hidden_opportunity", {})
    if opp:
        st.divider()
        st.subheader("Hidden Opportunity")
        with st.container(border=True):
            accent_bar("#10B981")
            st.markdown("**" + opp.get("opportunity", "") + "**")
            st.caption(opp.get("evidence", ""))
            st.success("First step: " + opp.get("suggested_action", ""))

# ══════════════════════════════════════════════════════════════════════════════
# SAUDI MARKET
# ══════════════════════════════════════════════════════════════════════════════
def page_saudi():
    hero("#10B981", "Layer 1 · Intelligence Agent", "Saudi Market Intelligence", "#065F46",
         "Monitors the Saudi enterprise AI landscape — Etimad/Nafi tenders, SDAIA/NCA/ZATCA, Vision 2030, sector momentum.")

    col_run, col_ref = st.columns([5, 1])
    with col_run:
        run_now = st.button("▶  Run Saudi Market Intelligence Now", use_container_width=True, key="sm_run")
    with col_ref:
        if st.button("↻", key="sm_ref"): st.rerun()

    if run_now:
        with st.spinner("Scanning Saudi market signals (30–90 seconds)…"):
            run_agent("saudi_market")

    out, rec = latest_output("saudi_market")
    if not out:
        st.info("No market report yet. Click Run to scan the Saudi enterprise AI landscape.")
        return

    dur = ("  ·  " + str(int(rec.duration_seconds)) + "s") if rec.duration_seconds else ""
    st.caption("Generated " + fmt_dt(rec.completed_at) + dur)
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
    sigs = out.get("enterprise_signals", [])
    if sigs:
        st.subheader("Enterprise AI Signals")
        for s in sigs:
            with st.container(border=True):
                accent_bar("#10B981")
                ca, cb = st.columns([6, 2])
                with ca:
                    st.markdown("**" + s.get("signal", "") + "**")
                    st.caption("Implication: " + s.get("implication_for_apex", ""))
                    st.success("Action: " + s.get("action_required", ""))
                with cb:
                    st.markdown("**" + s.get("sector", "") + "**")
                    urg = s.get("urgency", "")
                    st.caption(urg_icon(urg) + " " + urg)
                    st.caption(s.get("source", ""))

    st.divider()
    cl, cr = st.columns([3, 2])
    with cl:
        tenders = out.get("tender_alerts", [])
        st.subheader("Tender & Procurement Alerts")
        if tenders:
            for t in tenders:
                with st.container(border=True):
                    st.markdown("**" + t.get("tender_title", "") + "**")
                    st.caption(t.get("issuing_entity", "") + "  ·  Value: " + t.get("estimated_value", "TBC"))
                    st.caption(t.get("relevance_to_apex", ""))
                    st.success("Action: " + t.get("action", ""))
        else:
            st.info("No tender alerts in this scan.")
    with cr:
        for m in out.get("sector_momentum", []):
            mo = (m.get("momentum", "") or "").lower()
            if "accelerat" in mo:       arr = "↑ Accelerating"
            elif "slow" in mo or "declin" in mo: arr = "↓ Slowing"
            else:                       arr = "→ Stable"
            with st.container(border=True):
                st.markdown("**" + m.get("sector", "") + "** — " + arr)
                st.caption(m.get("key_driver", ""))
                st.caption("Opportunity: " + m.get("apex_opportunity", ""))
        for e in out.get("executive_moves", []):
            with st.container(border=True):
                st.markdown("**" + e.get("executive", "") + "**")
                st.caption(e.get("company", ""))
                st.caption(e.get("move", ""))
                st.caption("Outreach: " + e.get("suggested_outreach", ""))

# ══════════════════════════════════════════════════════════════════════════════
# PARTNER
# ══════════════════════════════════════════════════════════════════════════════
def page_partner():
    hero("#8B5CF6", "Layer 1 · Intelligence Agent", "Partner Intelligence", "#4C1D95",
         "Tracks global AI companies — funding rounds, GCC expansions, competitive threats, partner health scores.")

    col_run, col_ref = st.columns([5, 1])
    with col_run:
        run_now = st.button("▶  Run Partner Intelligence Now", use_container_width=True, key="pi_run")
    with col_ref:
        if st.button("↻", key="pi_ref"): st.rerun()

    if run_now:
        with st.spinner("Scanning global AI partner signals (30–90 seconds)…"):
            run_agent("partner")

    out, rec = latest_output("partner")
    if not out:
        st.info("No partner report yet. Click Run to scan global AI companies.")
        return

    dur = ("  ·  " + str(int(rec.duration_seconds)) + "s") if rec.duration_seconds else ""
    st.caption("Generated " + fmt_dt(rec.completed_at) + dur)
    st.divider()

    if out.get("executive_summary"):
        st.subheader("Partner Landscape Summary")
        st.info(out["executive_summary"])

    kpis = out.get("weekly_kpis", {})
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Companies Tracked",   kpis.get("companies_tracked", 0))
    k2.metric("Opportunities Found",  kpis.get("new_opportunities_found", 0))
    k3.metric("Contact Within 48h",   kpis.get("high_urgency_contacts", 0))
    k4.metric("Threats Flagged",      kpis.get("competitive_threats_flagged", 0))

    st.divider()
    flags = out.get("opportunity_flags", [])
    if flags:
        st.subheader("Opportunity Flags — Contact Now")
        for f in flags:
            urg = (f.get("urgency", "") or "").lower()
            if "48h" in urg:  urg_lbl = "🔴 Contact within 48h"
            elif "week" in urg: urg_lbl = "🟡 This week"
            else:               urg_lbl = "🟢 Monitor"
            fund_parts = [x for x in [f.get("funding_amount", ""), f.get("stage", "")] if x and x != "N/A"]
            fund = " · ".join(fund_parts)
            with st.container(border=True):
                accent_bar("#8B5CF6")
                ca, cb = st.columns([6, 2])
                with ca:
                    st.markdown("**" + f.get("company", "") + "**")
                    st.caption(f.get("event", ""))
                    st.caption("Saudi relevance: " + f.get("saudi_relevance", ""))
                    st.success("Action: " + f.get("recommended_action", ""))
                with cb:
                    st.caption(urg_lbl)
                    if fund: st.caption(fund)
                    st.caption(f.get("source", ""))

    st.divider()
    cl, cr = st.columns(2)
    with cl:
        scores = out.get("partner_health_scores", [])
        if scores:
            st.subheader("Partner Health Scores")
            for h in scores:
                hl = (h.get("health", "") or "").lower()
                if "grow" in hl:                         hico = "🟢"
                elif "declin" in hl:                     hico = "🔴"
                elif "risk" in hl:                       hico = "🟡"
                else:                                    hico = "🔵"
                with st.container(border=True):
                    st.markdown("**" + h.get("partner_category", "") + "** — " + hico + " " + h.get("health", ""))
                    st.caption(h.get("key_signal", ""))
                    st.caption("Action: " + h.get("action_for_apex", ""))
    with cr:
        threats = out.get("competitive_threats", [])
        if threats:
            st.subheader("Competitive Threats")
            for t in threats:
                with st.container(border=True):
                    st.markdown("**" + sev_icon(t.get("severity", "")) + " " + t.get("company", "") + "**")
                    st.caption("Type: " + t.get("threat_type", ""))
                    st.caption(t.get("evidence", ""))
                    st.error("Response: " + t.get("recommended_response", ""))

    trends = out.get("sector_investment_trends", [])
    if trends:
        st.divider()
        st.subheader("AI Investment Trends")
        ncols = min(len(trends), 4)
        cols  = st.columns(ncols)
        for i, t in enumerate(trends):
            with cols[i % ncols]:
                with st.container(border=True):
                    st.markdown("**" + t.get("sector", "") + "**")
                    st.caption(t.get("trend", ""))
                    cos = ", ".join((t.get("leading_companies") or [])[:3])
                    if cos: st.caption("Leaders: " + cos)
                    st.caption("Apex angle: " + t.get("apex_angle", ""))

# ══════════════════════════════════════════════════════════════════════════════
# SETTINGS
# ══════════════════════════════════════════════════════════════════════════════
def page_settings():
    st.markdown(
        '<div style="margin-bottom:24px;">'
        '<div style="font-size:11px;font-weight:700;color:#4F46E5;text-transform:uppercase;letter-spacing:2px;margin-bottom:6px;">Configuration</div>'
        '<h1 style="font-size:28px;font-weight:800;margin-bottom:4px;">Settings</h1>'
        '<p style="color:#64748B;font-size:14px;">Agent schedules, run history, and data management.</p>'
        '</div>',
        unsafe_allow_html=True
    )

    try:
        from config import GROQ_API_KEY, GROQ_MODEL
        groq_ok = bool(GROQ_API_KEY)
        model   = GROQ_MODEL
    except Exception:
        groq_ok = False
        model   = "unknown"

    k1, k2, k3 = st.columns(3)
    k1.metric("Backend",  "Online 🟢")
    k2.metric("Groq",     "Connected 🟢" if groq_ok else "Key missing 🟡")
    k3.metric("Model",    model)

    st.divider()
    st.subheader("Run History")
    choice  = st.selectbox("Select agent", ["CEO Intelligence", "Saudi Market", "Partner Intel"])
    aid_map = {"CEO Intelligence": "ceo", "Saudi Market": "saudi_market", "Partner Intel": "partner"}
    aid     = aid_map[choice]
    history = agent_history(aid)
    if history:
        import pandas as pd
        rows = [{
            "Run #":    r.id,
            "Status":   (r.status or "").upper(),
            "Trigger":  (r.triggered_by or "").capitalize(),
            "Started":  fmt_dt(r.started_at),
            "Duration": (str(int(r.duration_seconds)) + "s") if r.duration_seconds else "--",
            "Error":    (r.error or "")[:60] or "--",
        } for r in history]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No runs yet for " + choice + ".")

    st.divider()
    st.subheader("Danger Zone")
    with st.container(border=True):
        st.markdown(
            '<div style="font-size:14px;font-weight:700;color:#991B1B;margin-bottom:4px;">Clear All Agent Data</div>',
            unsafe_allow_html=True
        )
        st.caption("Permanently deletes all agent run history from the database. Cannot be undone.")
        if st.button("🗑 Clear All Data", type="secondary"):
            r, a = clear_data()
            st.success("Cleared " + str(r) + " runs and " + str(a) + " alerts.")

    st.divider()
    with st.expander("About Apex Command Center"):
        st.markdown("""
**Apex Command Center v1.0**

- **CEO Intelligence Agent** (Layer 0) — Daily brief, priority actions, market signals
- **Saudi Market Intelligence** (Layer 1) — Tenders, enterprise signals, executive moves
- **Global Partner Intelligence** (Layer 1) — Funding rounds, GCC expansions, competitive threats

**Stack:** Streamlit · SQLite · Groq (Llama 3.3 70B) · feedparser · NewsAPI
        """)

# ── Routing ────────────────────────────────────────────────────────────────────
routes = {
    "📊 Dashboard":        page_dashboard,
    "🧠 CEO Intelligence": page_ceo,
    "🌍 Saudi Market":     page_saudi,
    "🤝 Partner Intel":    page_partner,
    "⚙️ Settings":         page_settings,
}
routes[page]()
