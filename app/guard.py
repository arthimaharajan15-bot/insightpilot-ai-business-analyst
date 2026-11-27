import re
import sqlglot
from sqlglot import exp

FORBIDDEN_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "REPLACE",
    "GRANT",
    "REVOKE",
    "COPY",
    "ATTACH",
    "DETACH",
    "PRAGMA",
    "VACUUM",
    "CALL",
    "EXEC",
    "EXECUTE",
}


class SQLGuardError(ValueError):
    """Raised when generated SQL violates safety or read-only rules."""


def validate_and_sanitize_sql(sql: str, default_limit: int = 200, dialect: str = "postgres") -> str:
    """Validate that SQL is a safe read-only SELECT query and enforce a row limit."""
    cleaned = sql.strip()
    if not cleaned:
        raise SQLGuardError("Empty SQL query.")

    # Strip optional markdown code fences if an LLM included them
    cleaned = re.sub(r"^```(?:sql)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned).strip()

    # Reject multiple statements separated by semicolons
    statements = [stmt.strip() for stmt in cleaned.split(";") if stmt.strip()]
    if len(statements) != 1:
        raise SQLGuardError("Only a single SQL statement is allowed.")
    stmt_sql = statements[0]

    # Quick keyword check on standalone words
    tokens = {tok.upper() for tok in re.findall(r"[A-Za-z_]+", stmt_sql)}
    blocked = tokens.intersection(FORBIDDEN_KEYWORDS)
    if blocked:
        raise SQLGuardError(f"Forbidden SQL operation detected: {', '.join(sorted(blocked))}")

    try:
        parsed = sqlglot.parse_one(stmt_sql, read=dialect)
    except Exception as exc:
        raise SQLGuardError(f"Invalid SQL syntax: {exc}") from exc

    if not isinstance(parsed, exp.Select):
        raise SQLGuardError("Only SELECT queries are permitted.")

    if parsed.find(exp.Into):
        raise SQLGuardError("SELECT INTO is not permitted.")

    if parsed.args.get("limit") is None:
        parsed = parsed.limit(default_limit)

    return parsed.sql(dialect=dialect, pretty=True)