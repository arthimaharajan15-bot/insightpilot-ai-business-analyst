import pandas as pd


def detect_metric_anomalies(df: pd.DataFrame, metric_col: str, drop_threshold: float = -0.25) -> list[str]:
    """Flag period-over-period percentage drops exceeding drop_threshold."""
    if df is None or df.empty or metric_col not in df.columns or len(df) < 2:
        return []

    series = pd.to_numeric(df[metric_col], errors="coerce").dropna()
    if len(series) < 2:
        return []

    pct_changes = series.pct_change()
    alerts: list[str] = []
    for idx, change in pct_changes.dropna().items():
        if change <= drop_threshold:
            alerts.append(
                f"Alert at row {idx}: '{metric_col}' dropped by {change * 100:.1f}% compared to the previous period."
            )
    return alerts