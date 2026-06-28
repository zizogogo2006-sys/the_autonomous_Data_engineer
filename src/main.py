import os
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
