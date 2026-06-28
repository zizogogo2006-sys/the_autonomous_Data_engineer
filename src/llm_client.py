import os
from openai import OpenAI
from .models import TableSchema

client = OpenAI(
    base_url=os.getenv("API_BASE_URL", "https://openrouter.ai/api/v1"),
    api_key=os.getenv("API_KEY", "dummy_key")
)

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
