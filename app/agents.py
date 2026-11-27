from typing import TypedDict
import pandas as pd
from langgraph.graph import END, StateGraph
from app.db import run_query
from app.guard import SQLGuardError, validate_and_sanitize_sql
from app.llm import ask_llm
from app.rag import get_schema_context


class CopilotState(TypedDict):
    question: str
    sql_query: str
    error_message: str
    retries: int
    row_count: int
    result_preview: str
    summary: str
    data: pd.DataFrame


SQL_SYSTEM_PROMPT = """You are an expert PostgreSQL data analyst.
Generate a single, safe, read-only SELECT query answering the user's question.
Use only the tables and columns defined in the schema.
Return ONLY raw SQL with no explanation and no markdown code blocks."""

SUMMARY_SYSTEM_PROMPT = """You are a clear, objective AI Business Analyst.
Summarize the query results concisely using only the provided data.
Highlight key numbers, comparisons, and trends in plain business language."""


def generate_sql_node(state: CopilotState) -> dict:
    """Generate or revise a read-only PostgreSQL SELECT query."""
    schema_info = get_schema_context(state["question"])
    retry_note = ""
    if state.get("error_message"):
        retry_note = (
            f"\nPrevious attempt failed with error: {state['error_message']}\n"
            f"Previous SQL:\n{state.get('sql_query', '')}\n"
            "Fix the query while keeping it a safe SELECT statement."
        )

    prompt = f"""Schema & Rules:
{schema_info}

Question:
{state["question"]}
{retry_note}"""

    raw_sql = ask_llm(prompt=prompt, system_prompt=SQL_SYSTEM_PROMPT, temperature=0.0)
    return {
        "sql_query": raw_sql,
        "error_message": "",
        "retries": state.get("retries", 0) + 1,
    }


def validate_and_execute_node(state: CopilotState) -> dict:
    """Validate SQL safety and execute against PostgreSQL in read-only mode."""
    try:
        safe_sql = validate_and_sanitize_sql(state["sql_query"], default_limit=200)
        df = run_query(safe_sql, read_only=True)
        preview = df.head(20).to_string(index=False) if not df.empty else "No rows returned."
        return {
            "sql_query": safe_sql,
            "data": df,
            "row_count": len(df),
            "result_preview": preview,
            "error_message": "",
        }
    except (SQLGuardError, Exception) as exc:
        return {
            "data": pd.DataFrame(),
            "row_count": 0,
            "result_preview": "",
            "error_message": str(exc),
        }


def summarize_node(state: CopilotState) -> dict:
    """Generate a concise executive summary of the query output."""
    if state.get("error_message"):
        return {
            "summary": f"Could not complete the query after retries. Last error: {state['error_message']}"
        }

    prompt = f"""User Question:
{state["question"]}

Executed SQL:
{state["sql_query"]}

Total Rows Returned: {state["row_count"]}

Data Preview:
{state["result_preview"]}"""

    summary_text = ask_llm(prompt=prompt, system_prompt=SUMMARY_SYSTEM_PROMPT, temperature=0.0)
    return {"summary": summary_text}


def route_after_execution(state: CopilotState) -> str:
    """Retry SQL generation once on failure before summarizing."""
    if state.get("error_message") and state.get("retries", 0) < 2:
        return "generate_sql"
    return "summarize"


def build_copilot_graph():
    """Compile and return the LangGraph Business Analyst Copilot workflow."""
    graph = StateGraph(CopilotState)
    graph.add_node("generate_sql", generate_sql_node)
    graph.add_node("validate_and_execute", validate_and_execute_node)
    graph.add_node("summarize", summarize_node)

    graph.set_entry_point("generate_sql")
    graph.add_edge("generate_sql", "validate_and_execute")
    graph.add_conditional_edges(
        "validate_and_execute",
        route_after_execution,
        {
            "generate_sql": "generate_sql",
            "summarize": "summarize",
        },
    )
    graph.add_edge("summarize", END)
    return graph.compile()


copilot_app = build_copilot_graph()


def run_analyst_query(question: str) -> CopilotState:
    """Run a natural language business question through the InsightPilot graph."""
    initial_state: CopilotState = {
        "question": question,
        "sql_query": "",
        "error_message": "",
        "retries": 0,
        "row_count": 0,
        "result_preview": "",
        "summary": "",
        "data": pd.DataFrame(),
    }
    return copilot_app.invoke(initial_state)