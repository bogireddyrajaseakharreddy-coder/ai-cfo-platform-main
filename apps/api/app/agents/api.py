import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.agents.graph import assistant
from app.agents.providers import NotConfigured, get_model
from app.auth.access import Access

router = APIRouter(prefix="/assistant", tags=["Assistant"])
log = logging.getLogger(__name__)


class Question(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    organization_id: int
    question: str = Field(min_length=1, max_length=1000)


class Answer(BaseModel):
    answer: str
    role: str
    source: str


@router.post("", response_model=Answer)
def ask(request: Question, access: Access):
    access.organization(request.organization_id)
    try:
        model = get_model()
    except NotConfigured:
        raise HTTPException(503, "The assistant is not set up. Add a Gemini API key to use it") from None
    try:
        result = assistant.invoke(
            {
                "question": request.question,
                "organization_id": request.organization_id,
                "db": access.db,
                "model": model,
            }
        )
    except Exception:
        log.exception("Assistant failed")
        raise HTTPException(502, "The assistant could not answer. Please try again") from None
    return Answer(answer=result["answer"], role=result["role"], source=result["tool"])
