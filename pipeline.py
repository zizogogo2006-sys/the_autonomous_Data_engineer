import os
import duckdb
import pandas as pd
from typing import List
from pydantic import BaseModel
from openai import OpenAI

client = OpenAI(
    base_url=os.getenv("API_BASE_URL", "https://openrouter.ai/api/v1"),
    api_key=os.getenv("API_KEY")
)

DB_PATH = "warehouse.duckdb"

class ColumnSchema(BaseModel):
    name: str
    sql_type: str
    description: str

class TableSchema(BaseModel):
    table_name: str
    columns: List[ColumnSchema]

def infer_schema(sample_data: str, filename: str) -> TableSchema:
    prompt = f"Analyze this sample data from {filename} and infer the optimal DuckDB schema. Data:\n{sample_data}"
    
    response = client.chat.completions.create(
        model="nousresearch/hermes-3-llama-3.1-405b",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": "You are a senior data engineer. Output strict JSON matching the requested schema structure."},
            {"role": "user", "content": prompt}
        ]
    )
    return TableSchema.model_validate_json(response.choices[0].message.content)

def generate_cleaning_query(schema: TableSchema, filepath: str) -> str:
    prompt = f"Write a DuckDB SQL query to read '{filepath}', cast columns to {schema.model_dump_json()}, handle nulls, and insert into {schema.table_name}. Return ONLY valid SQL."
    
    response = client.chat.completions.create(
        model="nousresearch/hermes-3-llama-3.1-405b",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content.replace("```sql", "").replace("```", "").strip()

def process_file(filepath: str):
    print(f"Processing {filepath}...")
    
    sample = pd.read_csv(filepath, nrows=10).to_csv(index=False)
    
    schema = infer_schema(sample, os.path.basename(filepath))
    print(f"Inferred schema for {schema.table_name}")
    
    query = generate_cleaning_query(schema, filepath)
    
    with duckdb.connect(DB_PATH) as conn:
        conn.execute(query)
        
    print(f"Loaded {filepath} into {schema.table_name}")

if __name__ == "__main__":
    incoming_dir = "data/incoming"
    if os.path.exists(incoming_dir):
        for file in os.listdir(incoming_dir):
            if file.endswith(".csv"):
                process_file(os.path.join(incoming_dir, file))
