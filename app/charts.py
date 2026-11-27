import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def build_auto_chart(df: pd.DataFrame, title: str = "Query Result") -> go.Figure | None:
    """Build a Plotly bar or line chart when a DataFrame has categorical/date and numeric columns."""
    if df is None or df.empty or len(df.columns) < 2:
        return None

    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    non_numeric_cols = [col for col in df.columns if col not in numeric_cols]

    if not numeric_cols or not non_numeric_cols:
        return None

    x_col = non_numeric_cols[0]
    y_col = numeric_cols[0]

    if pd.api.types.is_datetime64_any_dtype(df[x_col]) or "date" in x_col.lower() or "month" in x_col.lower():
        fig = px.line(df, x=x_col, y=y_col, title=title, markers=True)
    else:
        fig = px.bar(df.head(20), x=x_col, y=y_col, title=title)

    fig.update_layout(margin=dict(l=20, r=20, t=45, b=20))
    return fig