"""
Agent 2: Saudi Market Intelligence Agent (Layer 1)
Monitors the Saudi enterprise AI landscape, tender alerts, and executive signals.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import json
from datetime import datetime, timezone
from services.groq_service import structured_chat
from services.news_service import get_saudi_ai_signals, search_newsapi

SYSTEM_PROMPT = """You are the Saudi Market Intelligence Agent for Apex AI.

Your purpose: monitor the Saudi enterprise AI landscape and surface actionable intelligence
for Apex's business development team. Apex deploys enterprise AI for Saudi banking,
healthcare, government, and Vision 2030 institutions.

Key sources you analyze: Saudi government portals (Etimad, Nafi), SDAIA, NCA, ZATCA announcements,
Vision 2030 program updates, CIO/CDO/CTO signals from Tier 1 Saudi targets,
Arabic and English news covering Saudi tech.

Always output structured, prioritized intelligence — not raw news. Every item must answer:
"What does this mean for Apex and what should the team do?"

Saudi AI Context:
- SDAIA: Saudi Data and AI Authority — primary AI regulator and champion
- NCA: National Cybersecurity Authority — governs data/AI security compliance
- ZATCA: Tax authority — major digitization buyer
- Etimad / Nafi: Government procurement portals for tenders
- Vision 2030: National transformation programs driving AI spend
- Key sectors: NEOM, PIF portfolio companies, Saudi Aramco, STC, SABIC, Al Rajhi, NCB"""

MARKET_BRIEF_TEMPLATE = """Analyze these Saudi market signals and produce a structured intelligence report as JSON.

Today's signals:
{signals_summary}

Additional signals from targeted search:
{targeted_signals}

Generate a Saudi Market Intelligence report with this EXACT JSON structure:
{{
  "date": "{today}",
  "generated_at": "{now}",
  "executive_summary": "2-3 sentences: state of the Saudi enterprise AI market today and Apex's position",
  "enterprise_signals": [
    {{
      "signal": "Specific development or announcement",
      "source": "Source name",
      "sector": "Banking / Healthcare / Government / Energy / Telecom / Other",
      "implication_for_apex": "Direct business implication",
      "action_required": "What Apex should do and when",
      "urgency": "Immediate (24h) / High (this week) / Medium (this month) / Monitor"
    }}
  ],
  "tender_alerts": [
    {{
      "tender_title": "Name or description of tender / RFP",
      "issuing_entity": "Government body or company",
      "estimated_value": "Value if known, else 'TBC'",
      "deadline": "Deadline if known",
      "relevance_to_apex": "Why this fits Apex's offer",
      "source": "Portal or news source",
      "action": "Recommended next step"
    }}
  ],
  "executive_moves": [
    {{
      "executive": "Name and title",
      "company": "Organization",
      "move": "What happened (appointed, quoted, announced)",
      "relevance": "Why Apex should care / engage",
      "suggested_outreach": "Suggested talking point for outreach"
    }}
  ],
  "sector_momentum": [
    {{
      "sector": "Sector name",
      "momentum": "Accelerating / Stable / Slowing",
      "key_driver": "What is driving the change",
      "apex_opportunity": "Specific opportunity to pursue"
    }}
  ],
  "weekly_kpis": {{
    "actionable_signals_found": 0,
    "high_urgency_signals": 0,
    "tender_alerts_found": 0,
    "sectors_covered": []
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

Ensure enterprise_signals has 4-6 items covering multiple sectors.
tender_alerts should list any procurement signals found, or note none if absent.
executive_moves should have 2-3 items if signals support it.
sector_momentum should cover at least 3 sectors."""


def _format_articles(articles: list, max_items: int = 12) -> str:
    lines = []
    for a in articles[:max_items]:
        title = a.get("title", "")
        summary = a.get("summary", "")[:250]
        source = a.get("source", "")
        pub = a.get("published", "")[:10] if a.get("published") else ""
        lines.append(f"• [{source}] {title} ({pub})\n  {summary}")
    return "\n".join(lines) if lines else "No signals retrieved."


def run() -> dict:
    """Execute the Saudi Market agent and return structured output dict."""
    now = datetime.now(timezone.utc)
    today = now.strftime("%A, %B %d, %Y")
    now_str = now.isoformat()

    # Fetch broad Saudi AI signals
    saudi_signals = get_saudi_ai_signals()

    # Targeted searches for high-value signals
    targeted = []
    for query in [
        "SDAIA Saudi AI regulation 2024 2025",
        "Saudi government tender procurement AI digital",
        "Vision 2030 enterprise technology contract",
        "Saudi banking healthcare CIO AI technology",
    ]:
        targeted.extend(search_newsapi(query, days_back=5, max_results=5))

    signals_summary = _format_articles(saudi_signals)
    targeted_summary = _format_articles(targeted, max_items=10)
    total_signals = len(saudi_signals) + len(targeted)

    user_prompt = MARKET_BRIEF_TEMPLATE.format(
        signals_summary=signals_summary,
        targeted_signals=targeted_summary,
        today=today,
        now=now_str,
    )

    raw = structured_chat(SYSTEM_PROMPT, user_prompt, max_tokens=5500)

    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    output = json.loads(raw)

    # Update KPIs with real counts
    if "weekly_kpis" in output:
        output["weekly_kpis"]["actionable_signals_found"] = len(output.get("enterprise_signals", []))
        output["weekly_kpis"]["high_urgency_signals"] = sum(
            1 for s in output.get("enterprise_signals", [])
            if s.get("urgency", "").startswith("Immediate") or s.get("urgency", "").startswith("High")
        )
        output["weekly_kpis"]["tender_alerts_found"] = len(output.get("tender_alerts", []))

    return output
