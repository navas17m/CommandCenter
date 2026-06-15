"""Pydantic schemas for API request/response."""
from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime


class AgentRunOut(BaseModel):
    id: int
    agent_id: str
    status: str
    triggered_by: str
    started_at: datetime
    completed_at: Optional[datetime]
    duration_seconds: Optional[float]
    output_json: Optional[str]
    error: Optional[str]

    model_config = {"from_attributes": True}


class AlertOut(BaseModel):
    id: int
    agent_id: str
    severity: str
    title: str
    body: str
    source_url: Optional[str]
    created_at: datetime
    read: int

    model_config = {"from_attributes": True}


class AgentStatusOut(BaseModel):
    agent_id: str
    display_name: str
    last_run: Optional[datetime]
    last_status: Optional[str]
    unread_alerts: int
    run_count_today: int
    kpi: str


class RunAgentResponse(BaseModel):
    run_id: int
    agent_id: str
    message: str


class ConfigUpdate(BaseModel):
    key: str
    value: str


class ScheduleOut(BaseModel):
    agent_id: str
    cron: str
    next_run: Optional[str]
    enabled: bool
