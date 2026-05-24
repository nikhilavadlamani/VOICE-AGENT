from __future__ import annotations

from langgraph.graph import END, StateGraph

from backend.app.agent import nodes
from backend.app.agent.state import AgentState
from backend.app.services.bigquery_service import BigQueryService, get_bigquery_service
from backend.app.services.llm_service import LLMService, get_llm_service


def _route_after_validation(state: AgentState) -> str:
    if state.get("validation_error"):
        retry_count = state.get("retry_count", 0)
        if retry_count <= 2:
            return "repair_sql"
        return "failed"
    return "execute_sql"


def _route_after_repair(state: AgentState) -> str:
    if state.get("error"):
        return "failed"
    return "validate_sql"


def build_sql_agent(
    bq: BigQueryService | None = None,
    llm: LLMService | None = None,
):
    bq = bq or get_bigquery_service()
    llm = llm or get_llm_service()

    graph = StateGraph(AgentState)

    graph.add_node("load_schema_context", lambda state: nodes.load_schema_context(state, bq))
    graph.add_node(
        "understand_question",
        lambda state: nodes.understand_question(state, llm),
    )
    graph.add_node("generate_sql", lambda state: nodes.generate_sql(state, llm))
    graph.add_node("validate_sql", lambda state: nodes.validate_sql(state, bq))
    graph.add_node("repair_sql", lambda state: nodes.handle_validation_failure(state, llm))
    graph.add_node("execute_sql", lambda state: nodes.execute_sql(state, bq))
    graph.add_node(
        "format_business_answer",
        lambda state: nodes.format_business_answer(state, llm),
    )
    graph.add_node(
        "failed",
        lambda state: {
            **state,
            "error": state.get("error")
            or state.get("validation_error")
            or "Unable to answer the question.",
            "answer": "",
        },
    )

    graph.set_entry_point("load_schema_context")
    graph.add_edge("load_schema_context", "understand_question")
    graph.add_edge("understand_question", "generate_sql")
    graph.add_edge("generate_sql", "validate_sql")
    graph.add_conditional_edges(
        "validate_sql",
        _route_after_validation,
        {
            "repair_sql": "repair_sql",
            "execute_sql": "execute_sql",
            "failed": "failed",
        },
    )
    graph.add_conditional_edges(
        "repair_sql",
        _route_after_repair,
        {"validate_sql": "validate_sql", "failed": "failed"},
    )
    graph.add_edge("execute_sql", "format_business_answer")
    graph.add_edge("format_business_answer", END)
    graph.add_edge("failed", END)

    return graph.compile()


class SQLAgentRunner:
    def __init__(
        self,
        bq: BigQueryService | None = None,
        llm: LLMService | None = None,
    ) -> None:
        self.graph = build_sql_agent(bq=bq, llm=llm)

    def run(self, question: str) -> AgentState:
        initial: AgentState = {
            "question": question.strip(),
            "retry_count": 0,
            "validation_notes": [],
            "columns": [],
            "rows": [],
            "row_count": 0,
        }
        return self.graph.invoke(initial)


def get_sql_agent() -> SQLAgentRunner:
    return SQLAgentRunner()
