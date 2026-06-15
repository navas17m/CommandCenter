"""
Apex Command Center — FastAPI Backend
Serves all 3 agent endpoints, scheduling, alerts, and config.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import json
import asyncio
from datetime import datetime, timezone, timedelta
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import init_db, get_db, AgentRun, Alert, AppConfig
from models import (
    AgentRunOut, AlertOut, AgentStatusOut,
    RunAgentResponse, ConfigUpdate, ScheduleOut,
)
from config import CEO_CRON, SAUDI_MARKET_CRON, PARTNER_CRON, GROQ_API_KEY

# ── App setup ─────────────────────────────────────────────────────────────────

app = FastAPI(
    title="Apex Command Center API",
    description="Controls CEO Intelligence, Saudi Market, and Partner Intelligence agents",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Scheduler (APScheduler) ───────────────────────────────────────────────────

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = AsyncIOScheduler(timezone="UTC")

AGENT_DISPLAY = {
    "ceo": "CEO Intelligence Agent",
    "saudi_market": "Saudi Market Intelligence Agent",
    "partner": "Global Partner Intelligence Agent",
}

AGENT_KPI = {
    "ceo": "Brief delivered by 7:15 AM Riyadh. Zero missed follow-ups.",
    "saudi_market": "≥3 actionable signals/week. Zero missed major tenders.",
    "partner": "Contact new partners within 48h. Zero missed GCC expansions.",
}


# ── DB Helpers ────────────────────────────────────────────────────────────────

def _latest_run(db: Session, agent_id: str) -> Optional[AgentRun]:
    return (
        db.query(AgentRun)
        .filter(AgentRun.agent_id == agent_id, AgentRun.status == "completed")
        .order_by(AgentRun.completed_at.desc())
        .first()
    )


def _runs_today(db: Session, agent_id: str) -> int:
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    return (
        db.query(AgentRun)
        .filter(AgentRun.agent_id == agent_id, AgentRun.started_at >= today_start)
        .count()
    )


def _unread_alerts(db: Session, agent_id: str) -> int:
    return (
        db.query(Alert)
        .filter(Alert.agent_id == agent_id, Alert.read == 0)
        .count()
    )


def _save_alerts_from_output(db: Session, agent_id: str, output: dict):
    """Extract and persist alerts embedded in an agent's output dict."""
    for alert in output.get("alerts", []):
        db.add(Alert(
            agent_id=agent_id,
            severity=alert.get("severity", "medium"),
            title=alert.get("title", "")[:490],
            body=alert.get("body", ""),
            source_url=alert.get("url"),
        ))
    db.commit()


# ── Agent Runner ──────────────────────────────────────────────────────────────

async def _run_agent_async(run_id: int, agent_id: str):
    """Execute an agent in the background and persist results."""
    from database import SessionLocal
    db = SessionLocal()
    run = db.query(AgentRun).filter(AgentRun.id == run_id).first()
    if not run:
        db.close()
        return

    run.status = "running"
    db.commit()

    try:
        start = datetime.now(timezone.utc)

        if agent_id == "ceo":
            from agents.ceo_agent import run as ceo_run
            output = await asyncio.to_thread(ceo_run)
        elif agent_id == "saudi_market":
            from agents.saudi_market_agent import run as saudi_run
            output = await asyncio.to_thread(saudi_run)
        elif agent_id == "partner":
            from agents.partner_agent import run as partner_run
            output = await asyncio.to_thread(partner_run)
        else:
            raise ValueError(f"Unknown agent: {agent_id}")

        end = datetime.now(timezone.utc)
        run.status = "completed"
        run.completed_at = end
        run.duration_seconds = (end - start).total_seconds()
        run.output_json = json.dumps(output)
        db.commit()

        _save_alerts_from_output(db, agent_id, output)

    except Exception as exc:
        run.status = "failed"
        run.error = str(exc)
        run.completed_at = datetime.now(timezone.utc)
        db.commit()
    finally:
        db.close()


def _schedule_run(agent_id: str):
    """Called by APScheduler — creates a run record and fires the agent."""
    from database import SessionLocal
    db = SessionLocal()
    run = AgentRun(agent_id=agent_id, triggered_by="schedule")
    db.add(run)
    db.commit()
    run_id = run.id
    db.close()
    asyncio.create_task(_run_agent_async(run_id, agent_id))


# ── Startup / Shutdown ────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    init_db()
    _setup_schedules()
    scheduler.start()


@app.on_event("shutdown")
async def shutdown_event():
    scheduler.shutdown(wait=False)


def _setup_schedules():
    """Register all three agent cron jobs."""
    _add_or_replace_job("ceo", CEO_CRON)
    _add_or_replace_job("saudi_market", SAUDI_MARKET_CRON)
    _add_or_replace_job("partner", PARTNER_CRON)


def _add_or_replace_job(agent_id: str, cron: str):
    parts = cron.split()
    if len(parts) != 5:
        return
    minute, hour, day, month, dow = parts
    job_id = f"agent_{agent_id}"
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)
    scheduler.add_job(
        _schedule_run,
        CronTrigger(minute=minute, hour=hour, day=day, month=month, day_of_week=dow),
        args=[agent_id],
        id=job_id,
        replace_existing=True,
    )


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"service": "Apex Command Center", "version": "1.0.0", "status": "running"}


@app.get("/api/health")
def health():
    configured = bool(GROQ_API_KEY)
    return {
        "status": "ok",
        "groq_configured": configured,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# ── Agent status ──────────────────────────────────────────────────────────────

@app.get("/api/agents/status", response_model=List[AgentStatusOut])
def all_agent_status(db: Session = Depends(get_db)):
    result = []
    for agent_id in ["ceo", "saudi_market", "partner"]:
        latest = _latest_run(db, agent_id)
        result.append(AgentStatusOut(
            agent_id=agent_id,
            display_name=AGENT_DISPLAY[agent_id],
            last_run=latest.completed_at if latest else None,
            last_status=latest.status if latest else None,
            unread_alerts=_unread_alerts(db, agent_id),
            run_count_today=_runs_today(db, agent_id),
            kpi=AGENT_KPI[agent_id],
        ))
    return result


# ── Trigger agents ────────────────────────────────────────────────────────────

@app.post("/api/agents/{agent_id}/run", response_model=RunAgentResponse)
async def run_agent(agent_id: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    if agent_id not in AGENT_DISPLAY:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found")

    # Check if already running
    running = (
        db.query(AgentRun)
        .filter(AgentRun.agent_id == agent_id, AgentRun.status == "running")
        .first()
    )
    if running:
        raise HTTPException(status_code=409, detail=f"Agent '{agent_id}' is already running")

    run = AgentRun(agent_id=agent_id, triggered_by="manual")
    db.add(run)
    db.commit()
    run_id = run.id

    background_tasks.add_task(_run_agent_async, run_id, agent_id)

    return RunAgentResponse(
        run_id=run_id,
        agent_id=agent_id,
        message=f"{AGENT_DISPLAY[agent_id]} started (run #{run_id})",
    )


# ── Get latest output ─────────────────────────────────────────────────────────

@app.get("/api/agents/{agent_id}/latest")
def agent_latest(agent_id: str, db: Session = Depends(get_db)):
    if agent_id not in AGENT_DISPLAY:
        raise HTTPException(status_code=404, detail="Agent not found")
    run = _latest_run(db, agent_id)
    if not run:
        return {"agent_id": agent_id, "output": None, "message": "No completed runs yet"}
    output = json.loads(run.output_json) if run.output_json else {}
    return {
        "agent_id": agent_id,
        "run_id": run.id,
        "completed_at": run.completed_at.isoformat() if run.completed_at else None,
        "duration_seconds": run.duration_seconds,
        "output": output,
    }


@app.get("/api/agents/{agent_id}/run/{run_id}")
def get_run_status(agent_id: str, run_id: int, db: Session = Depends(get_db)):
    run = db.query(AgentRun).filter(AgentRun.id == run_id, AgentRun.agent_id == agent_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return {
        "run_id": run.id,
        "status": run.status,
        "started_at": run.started_at.isoformat() if run.started_at else None,
        "completed_at": run.completed_at.isoformat() if run.completed_at else None,
        "duration_seconds": run.duration_seconds,
        "error": run.error,
    }


@app.get("/api/agents/{agent_id}/history", response_model=List[AgentRunOut])
def agent_history(agent_id: str, limit: int = 20, db: Session = Depends(get_db)):
    runs = (
        db.query(AgentRun)
        .filter(AgentRun.agent_id == agent_id)
        .order_by(AgentRun.started_at.desc())
        .limit(limit)
        .all()
    )
    return runs


# ── Alerts ────────────────────────────────────────────────────────────────────

@app.get("/api/alerts", response_model=List[AlertOut])
def get_alerts(
    agent_id: Optional[str] = None,
    severity: Optional[str] = None,
    unread_only: bool = False,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    q = db.query(Alert)
    if agent_id:
        q = q.filter(Alert.agent_id == agent_id)
    if severity:
        q = q.filter(Alert.severity == severity)
    if unread_only:
        q = q.filter(Alert.read == 0)
    return q.order_by(Alert.created_at.desc()).limit(limit).all()


@app.post("/api/alerts/{alert_id}/read")
def mark_alert_read(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.read = 1
    db.commit()
    return {"status": "ok"}


@app.post("/api/alerts/read-all")
def mark_all_read(agent_id: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Alert).filter(Alert.read == 0)
    if agent_id:
        q = q.filter(Alert.agent_id == agent_id)
    q.update({"read": 1})
    db.commit()
    return {"status": "ok"}


# ── Schedules ─────────────────────────────────────────────────────────────────

@app.get("/api/schedules", response_model=List[ScheduleOut])
def get_schedules():
    result = []
    for agent_id, default_cron in [("ceo", CEO_CRON), ("saudi_market", SAUDI_MARKET_CRON), ("partner", PARTNER_CRON)]:
        job = scheduler.get_job(f"agent_{agent_id}")
        next_run = job.next_run_time.isoformat() if job and job.next_run_time else None
        result.append(ScheduleOut(
            agent_id=agent_id,
            cron=default_cron,
            next_run=next_run,
            enabled=job is not None,
        ))
    return result


@app.post("/api/schedules/{agent_id}")
def update_schedule(agent_id: str, config: ConfigUpdate):
    if agent_id not in AGENT_DISPLAY:
        raise HTTPException(status_code=404, detail="Agent not found")
    cron = config.value.strip()
    _add_or_replace_job(agent_id, cron)
    return {"status": "ok", "agent_id": agent_id, "cron": cron}


# ── Config ────────────────────────────────────────────────────────────────────

@app.get("/api/config")
def get_config(db: Session = Depends(get_db)):
    rows = db.query(AppConfig).all()
    return {r.key: r.value for r in rows}


@app.post("/api/config")
def set_config(cfg: ConfigUpdate, db: Session = Depends(get_db)):
    existing = db.query(AppConfig).filter(AppConfig.key == cfg.key).first()
    if existing:
        existing.value = cfg.value
        existing.updated_at = datetime.now(timezone.utc)
    else:
        db.add(AppConfig(key=cfg.key, value=cfg.value))
    db.commit()
    return {"status": "ok", "key": cfg.key}


@app.post("/api/admin/clear-data")
def clear_all_data(db: Session = Depends(get_db)):
    """Delete all agent runs and alerts from the database."""
    runs_deleted   = db.query(AgentRun).delete()
    alerts_deleted = db.query(Alert).delete()
    db.commit()
    return {
        "status": "cleared",
        "agent_runs_deleted": runs_deleted,
        "alerts_deleted": alerts_deleted,
    }
