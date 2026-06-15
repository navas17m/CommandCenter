"""Groq LLM service wrapper."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# ── Compatibility patch ───────────────────────────────────────────────────────
# groq 0.12.x passes `proxies` to httpx.Client, which httpx 0.28+ removed.
# Strip the argument before it reaches httpx so both versions coexist.
import httpx as _httpx
_orig_client_init = _httpx.Client.__init__
_orig_async_init  = _httpx.AsyncClient.__init__

def _client_init_patched(self, *args, **kwargs):
    kwargs.pop("proxies", None)
    _orig_client_init(self, *args, **kwargs)

def _async_init_patched(self, *args, **kwargs):
    kwargs.pop("proxies", None)
    _orig_async_init(self, *args, **kwargs)

_httpx.Client.__init__      = _client_init_patched
_httpx.AsyncClient.__init__ = _async_init_patched
# ─────────────────────────────────────────────────────────────────────────────

from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL
from typing import Optional


def get_groq_client() -> Groq:
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not set. Please configure it in .env")
    return Groq(api_key=GROQ_API_KEY)


def chat(
    system_prompt: str,
    user_prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.3,
    max_tokens: int = 4096,
) -> str:
    """Send a chat completion request to Groq and return the response text."""
    client = get_groq_client()
    response = client.chat.completions.create(
        model=model or GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content.strip()


def structured_chat(
    system_prompt: str,
    user_prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.2,
    max_tokens: int = 6000,
) -> str:
    """Like chat() but instructs model to return JSON-structured output."""
    enhanced_system = (
        system_prompt
        + "\n\nIMPORTANT: Always respond with valid, well-structured JSON. "
        "Do not include markdown code fences or any text outside the JSON object."
    )
    return chat(enhanced_system, user_prompt, model, temperature, max_tokens)
