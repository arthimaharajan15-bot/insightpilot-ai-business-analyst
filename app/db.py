import os
from dotenv import load_dotenv
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

load_dotenv()


def get_database_url(read_only: bool = False) -> str:
    """Build PostgreSQL SQLAlchemy connection URL from environment variables."""
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "postgres")

    if read_only:
        user = os.getenv("POSTGRES_RO_USER", os.getenv("POSTGRES_USER", "postgres"))
        password = os.getenv("POSTGRES_RO_PASSWORD", os.getenv("POSTGRES_PASSWORD", "pass"))
    else:
        user = os.getenv("POSTGRES_USER", "postgres")
        password = os.getenv("POSTGRES_PASSWORD", "pass")

    return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"


def get_engine(read_only: bool = False) -> Engine:
    """Create and return a SQLAlchemy engine."""
    return create_engine(get_database_url(read_only=read_only), pool_pre_ping=True)


def run_query(sql: str, read_only: bool = True) -> pd.DataFrame:
    """Execute a SQL query and return the result as a pandas DataFrame."""
    engine = get_engine(read_only=read_only)
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)