# Apache Jira LLM Pipeline

This project scrapes issues from Apache Jira and converts them into a JSONL
dataset suitable for LLM training.

## Setup

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

## Run

```bash
python -m src.main --projects KAFKA --max-issues-per-project 10
```

Output JSONL files are written to `data/processed/` and logs to `logs/scraper.log`.
