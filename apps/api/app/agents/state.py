from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    question: str
    organization_id: int
    db: Any
    model: Any
    role: str
    tool: str
    answer: str
