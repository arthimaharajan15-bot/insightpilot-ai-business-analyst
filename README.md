# InsightPilot — AI Business Analyst Copilot

An AI-powered Business Analyst Copilot built with a modular Python architecture that converts natural-language business questions into safe, read-only SQL queries, executes them against PostgreSQL, and presents results with interactive tables, charts, and executive summaries.

## Key Features

- **LangGraph Workflow**: Orchestrates query generation, validation, execution, and business summarization cleanly across modular agent nodes.
- **SQL Safety Guardrails (`sqlglot`)**: Parses and validates generated SQL to enforce read-only (`SELECT`) queries and block destructive or unsafe statements (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, etc.).
- **Read-Only Database Access**: Connects via SQLAlchemy and PostgreSQL using dedicated read-only credentials (`analyst_ro`).
- **Interactive Streamlit UI**: Displays executive summaries, key takeaways, data tables, Plotly visualizations, and inspectable generated SQL.
- **Automated Evaluation Suite (`eval/`)**: Benchmarks analytical accuracy, latency, and safety guardrails against a curated test suite.
- **Containerization (`Dockerfile`)**: Packages the Streamlit application in a `python:3.11-slim` image exposed on port `8501`.

## Tech Stack

- **Language & Runtime**: Python 3.11
- **Orchestration & LLM**: LangGraph, Groq API (`openai/gpt-oss-120b`)
- **Database & SQL Safety**: PostgreSQL, SQLAlchemy, `sqlglot`
- **Data & Visualization**: Pandas, Plotly, Streamlit

## Project Structure

```text
insightpilot/
├── app/
│   ├── agents.py        # LangGraph workflow and query/summary orchestration
│   ├── alerts.py        # Anomaly and threshold alert logic
│   ├── charts.py        # Plotly chart builders
│   ├── db.py            # PostgreSQL connection and read-only query execution
│   ├── guard.py         # SQLGlot safety validation and read-only enforcement
│   ├── llm.py           # LLM client wrapper and prompt execution
│   └── rag.py           # Schema/context retrieval helpers
├── eval/
│   ├── questions.json   # Benchmark & adversarial safety test cases
│   └── run_eval.py      # Automated evaluation runner
├── data/                # Local datasets / sample data
├── load_data.py         # Load prepared data into PostgreSQL
├── prepare_data.py      # Data cleaning and preparation script
├── ui.py                # Streamlit web application entry point
├── Dockerfile           # Container definition for deployment
├── requirements.txt     # Python dependencies
└── .env                 # Environment variables (not committed to Git)
```
