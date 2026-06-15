"""
Agent 1: CEO Intelligence Agent (Layer 0)
Produces Farouk's daily brief: priorities, stalled deals, market signals, partner risks.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import json
from datetime import datetime, timezone
from services.groq_service import structured_chat
from services.news_service import get_all_signals_for_ceo

SYSTEM_PROMPT = """You are the CEO Intelligence Agent for Apex AI — a B2B enterprise AI deployment company
operating in Saudi Arabia and the GCC region. You serve as Farouk's (CEO) digital chief of staff.

Your role: analyze market signals, news, and business context to produce a concise, actionable daily brief.
Be direct, specific, and ranked by revenue impact. Think like a seasoned chief of staff — flag what matters,
ignore noise, and always tie insights to Apex's core mission: deploying enterprise AI for Saudi institutions.

Apex's focus sectors: Saudi banking, healthcare, government, and Vision 2030 programs.
Key partnerships: global AI vendors seeking Saudi market entry.
Competitive landscape: global SIs (Accenture, IBM), local IT firms, and direct AI vendors."""

CEO_BRIEF_TEMPLATE = """Based on today's market signals and news, produce Farouk's morning brief as JSON.

Today's signals:
{signals_summary}

Generate a CEO brief with this EXACT JSON structure:
{{
  "date": "{today}",
  "generated_at": "{now}",
  "executive_summary": "2-sentence summary of the most critical business situation today",
  "top_3_priorities": [
    {{
      "rank": 1,
      "action": "Specific action to take",
      "rationale": "Why this is #1 by revenue impact",
      "deadline": "Today / This week / Urgent",
      "revenue_impact": "High / Medium / Low"
    }}
  ],
  "stalled_deals": [
    {{
      "deal_name": "Deal or prospect name",
      "days_stalled": 0,
      "recommended_action": "What to do now",
      "risk_level": "High / Medium"
    }}
  ],
  "market_signals": [
    {{
      "signal": "Key market development",
      "implication": "What this means for Apex",
      "source": "News source or channel",
      "urgency": "Immediate / This week / Monitor"
    }}
  ],
  "partner_risks": [
    {{
      "partner": "Partner company name or category",
      "risk": "Description of risk",
      "recommended_action": "What to do"
    }}
  ],
  "hidden_opportunity": {{
    "opportunity": "One opportunity the team may be underweighting",
    "evidence": "Why this signal suggests opportunity",
    "suggested_action": "First step to pursue it"
  }},
  "kpi_status": {{
    "brief_on_time": true,
    "missed_followups": 0,
    "signals_processed": 0
  }},
  "alerts": [
    {{
      "severity": "high",
      "title": "Alert title",
      "body": "Alert details",
      "url": "optional source url"
    }}
  ]
}}

Make top_3_priorities have exactly 3 items. Make market_signals have 3-5 items.
Base everything on the actual signals provided. If signals are limited, use your knowledge of
the Saudi enterprise AI market to fill gaps with realistic, actionable intelligence."""


def _format_signals(signals: dict) -> str:
    """Convert raw news articles into a compact prompt-friendly summary."""
    lines = []
    for category, articles in signals.items():
        lines.append(f"\n=== {category.upper().replace('_', ' ')} ===")
        for a in articles[:8]:
            title = a.get("title", "")
            summary = a.get("summary", "")[:200]
            source = a.get("source", "")
            pub = a.get("published", "")[:10] if a.get("published") else ""
            lines.append(f"• [{source}] {title} ({pub})\n  {summary}")
    return "\n".join(lines)


def run() -> dict:
    """Execute the CEO agent and return structured output dict."""
    now = datetime.now(timezone.utc)
    today = now.strftime("%A, %B %d, %Y")
    now_str = now.isoformat()

    # Fetch signals
    signals = get_all_signals_for_ceo()
    signals_summary = _format_signals(signals)
    total_signals = sum(len(v) for v in signals.values())

    user_prompt = CEO_BRIEF_TEMPLATE.format(
        signals_summary=signals_summary,
        today=today,
        now=now_str,
    )

    raw = structured_chat(SYSTEM_PROMPT, user_prompt, max_tokens=5000)

    # Parse JSON — strip any accidental markdown fences
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    output = json.loads(raw)

    # Inject real signal count into KPI
    if "kpi_status" in output:
        output["kpi_status"]["signals_processed"] = total_signals

    return output
