from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.app.agent.graph import get_sql_agent
from backend.app.models.schemas import QueryRequest, QueryResponse

router = APIRouter(tags=["query"])


def _state_to_response(state: dict) -> QueryResponse:
    return QueryResponse(
        question=state.get("question", ""),
        intent=state.get("intent", ""),
        sql=state.get("sql", ""),
        answer=state.get("answer", ""),
        columns=state.get("columns", []),
        rows=state.get("rows", []),
        row_count=state.get("row_count", 0),
        validation_notes=state.get("validation_notes", []),
        error=state.get("error"),
    )


@router.post("/query", response_model=QueryResponse)
def run_query(payload: QueryRequest) -> QueryResponse:
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question is required.")

    agent = get_sql_agent()
    try:
        state = agent.run(question)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return _state_to_response(state)
