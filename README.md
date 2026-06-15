---
title: Apex Command Center
emoji: ⚡
colorFrom: indigo
colorTo: purple
sdk: streamlit
sdk_version: 1.32.0
app_file: app.py
pinned: false
license: mit
---

# ⚡ Apex Command Center

AI-powered intelligence dashboard for Apex AI — a Saudi B2B enterprise AI company.

## Agents

- **CEO Intelligence** (Layer 0) — Daily brief, priority actions, stalled deals, market signals
- **Saudi Market Intelligence** (Layer 1) — Tenders, enterprise AI signals, executive moves
- **Partner Intelligence** (Layer 1) — Funding rounds, GCC expansions, competitive threats

## Stack

Streamlit · SQLite · Groq (Llama 3.3 70B) · Python

## Setup

Set the following in your Space **Settings → Variables and secrets**:

| Secret | Value |
|--------|-------|
| `GROQ_API_KEY` | Your Groq API key from console.groq.com |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` |
| `NEWS_API_KEY` | Optional — newsapi.org key |
