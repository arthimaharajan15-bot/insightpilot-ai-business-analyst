import streamlit as st
from app.agents import run_analyst_query
from app.alerts import detect_metric_anomalies
from app.charts import build_auto_chart

st.set_page_config(page_title="InsightPilot - AI Business Analyst", layout="wide")

st.title("InsightPilot — AI Business Analyst Copilot")
st.caption("Ask natural language business questions over PostgreSQL with read-only SQL guardrails.")

with st.sidebar:
    st.header("Sample Questions")
    sample_questions = [
        "Total completed sales and profit by region?",
        "Top 5 products by total revenue?",
        "Monthly completed sales trend over time?",
        "Average discount and total profit by product category?",
    ]
    selected_sample = st.selectbox("Choose a starter question", [""] + sample_questions)
    drop_pct = st.slider("Anomaly drop threshold (%)", min_value=10, max_value=75, value=25, step=5)

question = st.text_input(
    "Enter your business question",
    value=selected_sample if selected_sample else "",
    placeholder="e.g., Which region generated the highest completed sales in 2026?",
)

if st.button("Analyze", type="primary") and question.strip():
    with st.spinner("Generating SQL, validating safety, and querying PostgreSQL..."):
        result = run_analyst_query(question.strip())

    if result.get("error_message") and result["data"].empty:
        st.error(result["error_message"])
    else:
        st.subheader("Executive Summary")
        st.write(result["summary"])

        df = result["data"]
        if not df.empty:
            numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
            if numeric_cols:
                anomalies = detect_metric_anomalies(df, numeric_cols[0], drop_threshold=-(drop_pct / 100.0))
                for alert in anomalies:
                    st.warning(alert)

            chart = build_auto_chart(df, title=question.strip())
            if chart is not None:
                st.plotly_chart(chart, use_container_width=True)

            st.subheader("Query Results")
            st.dataframe(df, use_container_width=True)

    with st.expander("Generated Read-Only SQL"):
        st.code(result.get("sql_query", ""), language="sql")