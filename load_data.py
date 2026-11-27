from pathlib import Path
import pandas as pd
from sqlalchemy import text
from app.db import get_engine


def load_tables_to_postgres(data_dir: Path) -> None:
    """Load CSV files into PostgreSQL and create a read-only user for safe querying."""
    engine = get_engine(read_only=False)

    table_files = {
        "regions": data_dir / "regions.csv",
        "customers": data_dir / "customers.csv",
        "products": data_dir / "products.csv",
        "orders": data_dir / "orders.csv",
        "order_items": data_dir / "order_items.csv",
    }

    with engine.begin() as conn:
        for table_name, csv_path in table_files.items():
            df = pd.read_csv(csv_path)
            if "order_date" in df.columns:
                df["order_date"] = pd.to_datetime(df["order_date"])
            df.to_sql(table_name, conn, if_exists="replace", index=False)
            print(f"Loaded {len(df)} rows into '{table_name}'")

        conn.execute(
            text(
                """
                DO $$
                BEGIN
                    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'analyst_ro') THEN
                        CREATE ROLE analyst_ro LOGIN PASSWORD 'ro_pass';
                    END IF;
                END
                $$;
                """
            )
        )
        conn.execute(text("GRANT CONNECT ON DATABASE postgres TO analyst_ro;"))
        conn.execute(text("GRANT USAGE ON SCHEMA public TO analyst_ro;"))
        conn.execute(text("GRANT SELECT ON ALL TABLES IN SCHEMA public TO analyst_ro;"))
        conn.execute(
            text("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO analyst_ro;")
        )
        print("Read-only user 'analyst_ro' is ready.")


if __name__ == "__main__":
    load_tables_to_postgres(Path("data"))