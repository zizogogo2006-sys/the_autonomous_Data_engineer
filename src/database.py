import duckdb
import os

DB_PATH = os.getenv("DB_PATH", "warehouse.duckdb")

def execute_query(query: str):
    with duckdb.connect(DB_PATH) as conn:
        conn.execute(query)
