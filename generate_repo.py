import os
import shutil
import subprocess

base_dir = r"C:\Users\ARES\.gemini\antigravity-ide\scratch\portfolio_website\projects\the_autonomous_Data_engineer"
os.chdir(base_dir)

# 1. Create Directories
dirs = ["src", "tests", ".github/workflows", "data/incoming"]
for d in dirs:
    os.makedirs(d, exist_ok=True)

# 2. Delete old pipeline.py
if os.path.exists("pipeline.py"):
    os.remove("pipeline.py")

# 3. Write src/models.py
with open("src/models.py", "w", encoding="utf-8") as f:
    f.write('''from typing import List
from pydantic import BaseModel

class ColumnSchema(BaseModel):
    name: str
    sql_type: str
    description: str

class TableSchema(BaseModel):
    table_name: str
    columns: List[ColumnSchema]
''')

# 4. Write src/llm_client.py
with open("src/llm_client.py", "w", encoding="utf-8") as f:
    f.write('''import os
from openai import OpenAI
from .models import TableSchema

client = OpenAI(
    base_url=os.getenv("API_BASE_URL", "https://openrouter.ai/api/v1"),
    api_key=os.getenv("API_KEY", "dummy_key")
)

def infer_schema(sample_data: str, filename: str) -> TableSchema:
    prompt = f"Analyze this sample data from {filename} and infer the optimal DuckDB schema. Data:\\n{sample_data}"
    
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
''')

# 5. Write src/database.py
with open("src/database.py", "w", encoding="utf-8") as f:
    f.write('''import duckdb
import os

DB_PATH = os.getenv("DB_PATH", "warehouse.duckdb")

def execute_query(query: str):
    with duckdb.connect(DB_PATH) as conn:
        conn.execute(query)
''')

# 6. Write src/main.py
with open("src/main.py", "w", encoding="utf-8") as f:
    f.write('''import os
import pandas as pd
from .llm_client import infer_schema, generate_cleaning_query
from .database import execute_query

def process_file(filepath: str):
    print(f"Processing {filepath}...")
    sample = pd.read_csv(filepath, nrows=10).to_csv(index=False)
    
    schema = infer_schema(sample, os.path.basename(filepath))
    print(f"Inferred schema for {schema.table_name}")
    
    query = generate_cleaning_query(schema, filepath)
    execute_query(query)
    
    print(f"Loaded {filepath} into {schema.table_name}")

if __name__ == "__main__":
    incoming_dir = "data/incoming"
    if os.path.exists(incoming_dir):
        for file in os.listdir(incoming_dir):
            if file.endswith(".csv"):
                process_file(os.path.join(incoming_dir, file))
''')

# 7. Write tests/test_pipeline.py
with open("tests/test_pipeline.py", "w", encoding="utf-8") as f:
    f.write('''from src.models import TableSchema, ColumnSchema

def test_schema_model():
    schema = TableSchema(
        table_name="users",
        columns=[ColumnSchema(name="id", sql_type="INTEGER", description="Primary key")]
    )
    assert schema.table_name == "users"
    assert len(schema.columns) == 1
''')

# 8. Write Dockerfile
with open("Dockerfile", "w", encoding="utf-8") as f:
    f.write('''FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "-m", "src.main"]
''')

# 9. Write docker-compose.yml
with open("docker-compose.yml", "w", encoding="utf-8") as f:
    f.write('''version: '3.8'

services:
  data_agent:
    build: .
    volumes:
      - ./data:/app/data
      - ./warehouse.duckdb:/app/warehouse.duckdb
    environment:
      - API_KEY=${API_KEY}
''')

# 10. Write requirements.txt
with open("requirements.txt", "w", encoding="utf-8") as f:
    f.write('''duckdb==0.10.0
pandas==2.2.0
pydantic==2.6.0
openai==1.12.0
pytest==8.0.0
''')

# 11. Write .github/workflows/main.yml
with open(".github/workflows/main.yml", "w", encoding="utf-8") as f:
    f.write('''name: Test Pipeline

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    - name: Run tests
      run: |
        pytest
''')

# 12. Rewrite README.md
with open("README.md", "w", encoding="utf-8") as f:
    f.write('''# Autonomous Data Engineer Microservice

Data pipelines break when source schemas change. This service handles messy files autonomously.

It uses an LLM (Hermes 3) to infer schemas from raw CSV files, generate DuckDB SQL queries to clean anomalies, and load the structured data into a local analytical warehouse.

## Architecture

* **Modular Design:** Split into `models`, `llm_client`, and `database` layers.
* **LLM Engine:** OpenRouter (Hermes 3) for zero-cost, high-reasoning schema inference.
* **Validation:** Pydantic enforces strict JSON outputs from the LLM.
* **Storage:** DuckDB handles local ETL execution.
* **Infrastructure:** Dockerized for consistent execution. GitHub Actions for CI.

## Usage

1. Create a `.env` file with `API_KEY`.
2. Run `docker-compose up --build`.
3. Drop CSV files into `data/incoming/`. The agent will parse, build the table, and load the data.
''')

# 13. Git commit and push
subprocess.run(["git", "add", "."])
subprocess.run(["git", "commit", "-m", "Refactor: Enterprise microservice architecture"])
subprocess.run(["git", "push", "-u", "origin", "master"])
