# Autonomous Data Engineer Microservice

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
