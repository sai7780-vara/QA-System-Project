"""Startup loader: fetch messages and build the knowledge graph."""


from __future__ import annotations

from typing import Any, List, Dict

import httpx

from .config import cfg
from .knowledge_graph import kg
from .qa_engine import qa_engine


async def _fetch_messages() -> List[Dict[str, Any]]:
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(cfg.MESSAGES_API_URL, follow_redirects=True)
        resp.raise_for_status()
        data = resp.json()

    if isinstance(data, dict) and "items" in data:
        return data["items"]
    if isinstance(data, list):
        return data
    raise RuntimeError("Unexpected /messages response format.")


async def load_messages_and_build_graph() -> None:
    try:
        msgs = await _fetch_messages()
    except Exception as e:  # pragma: no cover
        print(f"[startup] Failed to load messages: {e}")
        return

    kg.ingest_messages(msgs)
    qa_engine.mark_ready()
    print(f"[startup] Knowledge graph built with {sum(len(v) for v in kg.by_member.values())} facts.")
