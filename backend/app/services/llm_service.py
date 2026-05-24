from __future__ import annotations

import json
import re
from functools import lru_cache

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_vertexai import ChatVertexAI

from backend.app.config import Settings, get_settings


class LLMService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.llm = ChatVertexAI(
            model_name=self.settings.gemini_model,
            project=self.settings.project_id,
            location=self.settings.vertex_ai_location,
            temperature=0.1,
            max_output_tokens=2048,
        )

    def understand_question(self, question: str, schema_context: str) -> str:
        prompt = f"""You are a healthcare analytics assistant.
Given the user question and schema, summarize the business intent in one sentence.
Mention the likely metrics, dimensions, filters, and time scope if implied.

Schema:
{schema_context}

Question: {question}
"""
        response = self.llm.invoke([HumanMessage(content=prompt)])
        return str(response.content).strip()

    def generate_sql(self, question: str, intent: str, schema_context: str) -> str:
        system = """You are an expert BigQuery SQL analyst for a healthcare dataset.
Rules:
- Output ONLY raw SQL, no markdown fences or explanation.
- Use SELECT only.
- Always reference the exact table name provided in the schema context.
- Column names contain spaces; always wrap them in backticks.
- Prefer aggregates and GROUP BY for business questions.
- Include ORDER BY when ranking results.
- Always include LIMIT (default 100 unless user asks for top N).
- Use SAFE_DIVIDE for ratios.
- Format currency fields from `Billing Amount`.
"""
        user = f"""Schema:
{schema_context}

Business intent: {intent}
User question: {question}

Generate BigQuery SQL."""
        response = self.llm.invoke(
            [SystemMessage(content=system), HumanMessage(content=user)]
        )
        return self._extract_sql(str(response.content))

    def format_business_answer(
        self,
        question: str,
        intent: str,
        sql: str,
        columns: list[str],
        rows: list[dict],
    ) -> str:
        preview = rows[:20]
        payload = {
            "question": question,
            "intent": intent,
            "sql": sql,
            "columns": columns,
            "rows": preview,
            "row_count": len(rows),
        }
        prompt = f"""You are an executive healthcare analyst.
Write a concise business answer (3-6 sentences) based on the query results.
Lead with the key insight and include specific numbers with units.
Use USD for billing amounts. Mention row count if results are truncated.
Do not mention SQL or databases.

Data:
{json.dumps(payload, default=str, indent=2)}
"""
        response = self.llm.invoke([HumanMessage(content=prompt)])
        return str(response.content).strip()

    @staticmethod
    def _extract_sql(text: str) -> str:
        fenced = re.search(r"```(?:sql)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
        if fenced:
            return fenced.group(1).strip()
        return text.strip()


@lru_cache
def get_llm_service() -> LLMService:
    return LLMService()
