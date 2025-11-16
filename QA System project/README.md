# Member QA Service V3 – Knowledge Graph + Rule-Based QA

This project is a **third, completely different solution** to the same assessment.

- V1: TF-IDF + LLM (RAG)
- V2: SentenceTransformer embeddings (semantic search)
- **V3 (this repo): spaCy NER + Knowledge Graph + rule-based reasoning**

No TF-IDF, no embeddings, no LLM. All logic is based on:
- Named Entity Recognition (PERSON, GPE, DATE)
- A small in-memory knowledge graph
- Simple reasoning rules

---

## Architecture

```text
app/
  main.py            # FastAPI app and startup wiring
  router.py          # /ask endpoint
  models/
    schemas.py       # AskResponse model
  service/
    config.py        # MESSAGES_API_URL config
    loader.py        # fetch /messages and build KG on startup
    ner.py           # spaCy NER helper
    knowledge_graph.py  # Fact model and KnowledgeGraph class
    qa_engine.py     # Rule-based QA engine
```

### Data Flow

1. On startup, `loader.load_messages_and_build_graph()` calls the external `/messages` API.
2. Each message is processed:
   - Extract entities with spaCy (`PERSON`, `GPE`, `DATE`).
   - Build `Fact` objects such as *trip facts* (person + city + optional date).
3. Facts are stored in an in-memory **knowledge graph** keyed by member.
4. When a user calls `/ask?question=...`:
   - The engine runs NER on the question.
   - If it finds a **person + city** → it searches the graph for matching trip facts.
   - If only a **person** → it returns the latest fact about that person.
   - Otherwise → returns a helpful generic message.

---

## Endpoint

### `GET /ask`

Query params:
- `question` (string, required, min length 3)

Response:
```json
{ "answer": "..." }
```

Example:
```bash
curl "http://localhost:8000/ask?question=When%20is%20Layla%20going%20to%20London%3F"
```

Depending on the underlying `/messages` data, you might get something like:

```json
{
  "answer": "Layla mentioned a trip to London around March 2024: \"I'm going to London in March 2024 for a week\""
}
```

---

## Running Locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

# IMPORTANT: install the spaCy English model
python -m spacy download en_core_web_sm

# Optional: override if needed
export MESSAGES_API_URL="http://november7-730026606190.europe-west1.run.app/messages/" 

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open in browser:
- Swagger UI: http://127.0.0.1:8000/docs

---

## Design Rationale

The goal of this solution is to show a **completely different approach** to the same problem:

- Instead of vector search, we build a **structured representation** of messages.
- Instead of LLMs, we rely on a **transparent rule-based engine**.
- This makes the behavior easy to explain and deterministic.

Examples of rules:
- *If question has PERSON + GPE → treat as 'trip to city' query.*
- *If question has only PERSON → return latest fact about that person.*

This clearly differentiates the project from the other two submissions.
