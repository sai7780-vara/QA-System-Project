from fastapi import FastAPI
from .router import qa_router
from .service.loader import load_messages_and_build_graph

app = FastAPI(
    title="Member QA Service V3 - Knowledge Graph",
    description="Rule-based QA using spaCy NER and an in-memory knowledge graph."
)

@app.on_event("startup")
async def startup_event():
    await load_messages_and_build_graph()

app.include_router(qa_router)
