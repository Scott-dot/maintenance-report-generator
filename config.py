# config.py
LLM_PROVIDER = "ollama"  # switch to "claude" for better output

OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_URL = "http://localhost:11434/api/generate"

CLAUDE_MODEL = "claude-sonnet-4-20250514"

# Report settings
WORK_ORDERS_PATH = "./data/work_orders.csv"
OUTPUT_PATH = "./output/maintenance_report.html"