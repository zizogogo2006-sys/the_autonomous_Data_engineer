# Autonomous Data Engineer Pipeline

Data pipelines break when source schemas change. This system fixes that.

It uses an LLM (Hermes 3) to autonomously infer schemas from messy CSV files, generate DuckDB SQL queries to clean anomalies, and load the structured data into a local analytical warehouse. 

## Architecture

* **LLM Engine:** OpenRouter (Hermes 3) for zero-cost, high-reasoning schema inference.
* **Validation:** Pydantic enforces strict JSON outputs from the LLM.
* **Storage:** DuckDB handles the local ETL execution and storage.

## Usage

Set your environment variables (`API_KEY`, `API_BASE_URL`), drop a CSV into `data/incoming`, and run the script. The agent will parse the file, build the table, and load the data.
