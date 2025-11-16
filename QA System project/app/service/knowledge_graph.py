"""Simple in-memory knowledge graph built from messages.

The goal is not to be fully general, but to demonstrate that we can:

- Parse messages
- Extract entities (member, city, date)
- Turn them into structured 'facts' for later QA
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from .ner import extract_entities


@dataclass
class Fact:
    member: str
    kind: str               # e.g. "trip", "generic"
    city: Optional[str]
    date: Optional[str]
    sentence: str           # short text from the message


class KnowledgeGraph:
    def __init__(self) -> None:
        # member -> list of facts
        self.by_member: Dict[str, List[Fact]] = {}

    @staticmethod
    def _get_member_name(msg: Dict[str, Any]) -> str:
        for key in ("member_name", "member", "sender", "from"):
            if key in msg and msg[key]:
                return str(msg[key])
        return "<unknown>"

    @staticmethod
    def _get_message_text(msg: Dict[str, Any]) -> str:
        for key in ("message", "text", "body", "content"):
            if key in msg and msg[key]:
                return str(msg[key])
        return ""

    def ingest_messages(self, messages: List[Dict[str, Any]]) -> None:
        """Convert raw messages into structured facts."""
        self.by_member.clear()
        for m in messages:
            member = self._get_member_name(m)
            text = self._get_message_text(m)
            if not text:
                continue

            ents = extract_entities(text)
            persons = ents.get("PERSON", [])
            gpes = ents.get("GPE", [])
            dates = ents.get("DATE", [])

            # If message mentions at least one person & location -> treat as a "trip" fact
            if (persons or member != "<unknown>") and gpes:
                main_person = persons[0] if persons else member
                dest = gpes[0]
                date = dates[0] if dates else None
                fact = Fact(
                    member=main_person,
                    kind="trip",
                    city=dest,
                    date=date,
                    sentence=text,
                )
            else:
                # Generic fact
                fact = Fact(
                    member=member,
                    kind="generic",
                    city=gpes[0] if gpes else None,
                    date=dates[0] if dates else None,
                    sentence=text,
                )

            self.by_member.setdefault(fact.member, []).append(fact)

    # ---- Query methods ----

    def find_trips(self, person: str, city: Optional[str] = None) -> List[Fact]:
        """Return all 'trip' facts for a person, optionally filtered by city."""
        results: List[Fact] = []
        for member, facts in self.by_member.items():
            if member.lower() != person.lower():
                continue
            for f in facts:
                if f.kind != "trip":
                    continue
                if city and (not f.city or f.city.lower() != city.lower()):
                    continue
                results.append(f)
        return results

    def last_fact_about(self, person: str) -> Optional[Fact]:
        facts = []
        for member, member_facts in self.by_member.items():
            if member.lower() == person.lower():
                facts.extend(member_facts)
        if not facts:
            return None
        return facts[-1]


# Global knowledge graph instance
kg = KnowledgeGraph()
