from __future__ import annotations

from langchain_core.messages import HumanMessage

from backend.app.agent.state import AgentState
from backend.app.services.bigquery_service import BigQueryService
from backend.app.services.llm_service import LLMService


def understand_question(state: AgentState, llm: LLMService) -> AgentState:
    intent = llm.understand_question(
        question=state["question"],
        schema_context=state["schema_context"],
    )
    return {**state, "intent": intent}


def load_schema_context(state: AgentState, bq: BigQueryService) -> AgentState:
    return {**state, "schema_context": bq.schema_context_text()}


def generate_sql(state: AgentState, llm: LLMService) -> AgentState:
    sql = llm.generate_sql(
        question=state["question"],
        intent=state.get("intent", ""),
        schema_context=state["schema_context"],
    )
    return {**state, "sql": sql, "validation_error": None}


def validate_sql(state: AgentState, bq: BigQueryService) -> AgentState:
    sql = state.get("sql", "")
    notes: list[str] = []
    is_valid, local_notes = bq.validate_sql(sql)
    notes.extend(local_notes)
    if not is_valid:
        return {
            **state,
            "validation_notes": notes,
            "validation_error": "; ".join(local_notes),
        }

    dry_run_ok, dry_run_error = bq.dry_run(sql)
    if not dry_run_ok:
        return {
            **state,
            "validation_notes": notes,
            "validation_error": dry_run_error or "Dry run failed.",
        }

    return {**state, "validation_notes": notes, "validation_error": None}


def execute_sql(state: AgentState, bq: BigQueryService) -> AgentState:
    columns, rows, row_count = bq.execute_sql(state["sql"])
    return {
        **state,
        "columns": columns,
        "rows": rows,
        "row_count": row_count,
        "error": None,
    }


def format_business_answer(state: AgentState, llm: LLMService) -> AgentState:
    answer = llm.format_business_answer(
        question=state["question"],
        intent=state.get("intent", ""),
        sql=state.get("sql", ""),
        columns=state.get("columns", []),
        rows=state.get("rows", []),
    )
    return {**state, "answer": answer}


def handle_validation_failure(state: AgentState, llm: LLMService) -> AgentState:
    retry_count = state.get("retry_count", 0) + 1
    if retry_count > 2:
        return {
            **state,
            "retry_count": retry_count,
            "error": state.get("validation_error") or "SQL validation failed.",
        }

    repair_prompt = f"""The previous SQL failed validation.
Error: {state.get('validation_error')}
Previous SQL:
{state.get('sql')}

Schema:
{state.get('schema_context')}

Question: {state.get('question')}

Return corrected BigQuery SQL only."""
    sql = llm._extract_sql(
        str(llm.llm.invoke([HumanMessage(content=repair_prompt)]).content)
    )
    return {
        **state,
        "sql": sql,
        "retry_count": retry_count,
        "validation_error": None,
    }
