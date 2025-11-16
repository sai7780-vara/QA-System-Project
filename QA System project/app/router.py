from fastapi import APIRouter, Query, HTTPException
from .service.qa_engine import qa_engine
from .models.schemas import AskResponse

qa_router = APIRouter(prefix="/ask", tags=["Question Answering"])

@qa_router.get("", response_model=AskResponse)
async def ask(question: str = Query(..., min_length=3)):
    """Answer a natural-language question based on member messages."""
    try:
        answer = qa_engine.answer(question)
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    return AskResponse(answer=answer)
