"""
Agent 3: Global Partner Intelligence Agent (Layer 1)
Tracks global AI companies — funding, product launches, GTM moves, Saudi relevance.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import json
from datetime import datetime, timezone
from services.groq_service import structured_chat
from services.news_service import get_partner_intelligence_signals, search_newsapi

SYSTEM_PROMPT = """You are the Global Partner Intelligence Agent for Apex AI.

Your purpose: track every relevant global AI company and surface partnership opportunities,
competitive threats, and GTM moves that matter for Apex's Saudi Arabia business.

Apex AI is a Saudi-based B2B enterprise AI deployment company. We partner with global AI
vendors to bring their technology into Saudi enterprises. We are NOT a software company —
we are a deployment and integration partner. Our value: local relationships, regulatory knowledge,
Arabic language support, Vision 2030 alignment.

What you watch for:
1. New funding rounds at AI companies that could be seeking MENA/GCC partners
2. Global AI companies announcing MENA, Middle East, or Saudi expansion
3. Competitive threats: companies trying to enter Saudi AI market directly (bypassing partners)
4. Product launches that could become part of Apex's solution portfolio
5. Partner health signals: existing partners going quiet, pivoting, or being acquired

Partner scoring criteria:
- Saudi/GCC relevance: does their tech apply to Saudi banking/gov/healthcare?
- Deployment readiness: do they have Arabic support and on-prem options?
- Partner openness: do they have a partner program?
- Timing: are they actively expanding into MENA?"""

PARTNER_BRIEF_TEMPLATE = """Analyze these global AI and startup signals. Produce a partner intelligence report as JSON.

Today's signals:
{signals_summary}

Targeted searches:
{targeted_summary}

Generate a Global Partner Intelligence report with this EXACT JSON structure:
{{
  "date": "{today}",
  "generated_at": "{now}",
  "executive_summary": "2-3 sentences on the global AI partner landscape and Apex's most urgent partnership opportunities",
  "opportunity_flags": [
    {{
      "company": "Company name",
      "event": "What happened (funding round, MENA announcement, product launch)",
      "funding_amount": "Amount if applicable, else N/A",
      "stage": "Series A / B / C / IPO / etc.",
      "saudi_relevance": "Why this company matters for Saudi market",
      "recommended_action": "Contact their partnerships team / Monitor / Research further",
      "urgency": "Contact within 48h / This week / Monitor",
      "source": "Source name",
      "url": "optional url"
    }}
  ],
  "partner_health_scores": [
    {{
      "partner_category": "Category of partner (e.g. 'Enterprise LLM providers', 'AI security vendors')",
      "health": "Growing / Stable / Declining / At risk",
      "key_signal": "What's driving this assessment",
      "action_for_apex": "What Apex should do"
    }}
  ],
  "competitive_threats": [
    {{
      "company": "Competitor or potential threat",
      "threat_type": "Direct competitor / Channel conflict / Talent drain / etc.",
      "evidence": "What signals indicate this threat",
      "severity": "High / Medium / Low",
      "recommended_response": "How Apex should respond"
    }}
  ],
  "sector_investment_trends": [
    {{
      "sector": "AI sector (e.g. 'Agentic AI', 'AI security', 'Healthcare AI')",
      "trend": "Description of investment/growth trend",
      "leading_companies": ["Company A", "Company B"],
      "apex_angle": "How Apex can leverage this trend"
    }}
  ],
  "weekly_kpis": {{
    "companies_tracked": 0,
    "new_opportunities_found": 0,
    "high_urgency_contacts": 0,
    "competitive_threats_flagged": 0
  }},
  "alerts": [
    {{
      "severity": "high",
      "title": "Alert title",
      "body": "Alert details",
      "url": "optional url"
    }}
  ]
}}

opportunity_flags should have 4-7 items with diverse companies.
partner_health_scores should cover 4-5 partner categories relevant to Apex.
competitive_threats should have 2-4 realistic threats.
sector_investment_trends should cover 3-4 AI sectors.
Only include high alerts for genuinely time-sensitive signals (GCC expansion announcements, direct competitors)."""


def _format_articles(articles: list, max_items: int = 15) -> str:
    lines = []
    for a in articles[:max_items]:
        title = a.get("title", "")
        summary = a.get("summary", "")[:250]
        source = a.get("source", "")
        pub = a.get("published", "")[:10] if a.get("published") else ""
        lines.append(f"• [{source}] {title} ({pub})\n  {summary}")
    return "\n".join(lines) if lines else "No signals retrieved."


def run() -> dict:
    """Execute the Partner Intelligence agent and return structured output dict."""
    now = datetime.now(timezone.utc)
    today = now.strftime("%A, %B %d, %Y")
    now_str = now.isoformat()

    # Broad partner/startup signals
    partner_signals = get_partner_intelligence_signals()

    # Targeted GCC/MENA signals
    targeted = []
    for query in [
        "AI company Middle East GCC Saudi Arabia expansion partnership 2025",
        "enterprise AI funding Series B C 2025 startup",
        "AI platform MENA launch announce partnership",
        "artificial intelligence company Saudi deployment",
    ]:
        targeted.extend(search_newsapi(query, days_back=5, max_results=6))

    signals_summary = _format_articles(partner_signals)
    targeted_summary = _format_articles(targeted, max_items=12)
    total_tracked = len(set(a.get("title", "") for a in partner_signals + targeted))

    user_prompt = PARTNER_BRIEF_TEMPLATE.format(
        signals_summary=signals_summary,
        targeted_summary=targeted_summary,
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

    # Update KPIs
    if "weekly_kpis" in output:
        output["weekly_kpis"]["companies_tracked"] = total_tracked
        output["weekly_kpis"]["new_opportunities_found"] = len(output.get("opportunity_flags", []))
        output["weekly_kpis"]["high_urgency_contacts"] = sum(
            1 for o in output.get("opportunity_flags", [])
            if "48h" in o.get("urgency", "") or "week" in o.get("urgency", "").lower()
        )
        output["weekly_kpis"]["competitive_threats_flagged"] = len(output.get("competitive_threats", []))

    return output
