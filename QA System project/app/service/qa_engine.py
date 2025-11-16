"""Rule-based QA engine on top of the knowledge graph."""

from __future__ import annotations

from typing import Optional

from .knowledge_graph import kg, Fact
from .ner import extract_entities


class QAEngine:
    def __init__(self) -> None:
        self._ready = False

    def mark_ready(self) -> None:
        self._ready = True

    def ensure_ready(self) -> None:
        if not self._ready:
            raise RuntimeError("Knowledge graph not built yet. Start-up may have failed.")

    def _answer_trip_question(self, person: str, city: Optional[str]) -> str:
        trips = kg.find_trips(person, city)
        if not trips:
            if city:
                return f"I couldn't find any trip information about {person} to {city} in the messages."
            return f"I couldn't find any trip information about {person} in the messages."

        # Use the most recent fact (last one)
        fact: Fact = trips[-1]
        if fact.city and fact.date:
            return f"{fact.member} mentioned a trip to {fact.city} around {fact.date}: \"{fact.sentence}\""
        if fact.city:
            return f"{fact.member} mentioned {fact.city} in a trip-related message: \"{fact.sentence}\""
        return f"{fact.member} mentioned a trip in the message: \"{fact.sentence}\""

    def _answer_generic_person(self, person: str) -> str:
        f = kg.last_fact_about(person)
        if not f:
            return f"I couldn't find any messages about {person}."
        return f"The latest message I found about {person} is: \"{f.sentence}\""

    def answer(self, question: str) -> str:
        self.ensure_ready()

        ents = extract_entities(question)
        persons = ents.get("PERSON", [])
        gpes = ents.get("GPE", [])

        person = persons[0] if persons else None
        city = gpes[0] if gpes else None

        # Simple interpretation:
        # - If question mentions person + city -> assume trip question
        # - If only person -> generic latest fact
        # - Otherwise -> fallback generic message
        if person and city:
            return self._answer_trip_question(person, city)
        if person:
            return self._answer_generic_person(person)

        return (
            "I use a simple rule-based system built from member messages. "
            "Please include at least a person name (and optionally a city) in your question."
        )


qa_engine = QAEngine()
