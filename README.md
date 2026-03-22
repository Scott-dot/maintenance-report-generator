# Maintenance Report Generator

An automated maintenance intelligence pipeline that transforms work order data
into a styled HTML report using LLM-generated narratives.

Built as a portfolio project demonstrating LLM integration in a data engineering
context — specifically the pattern of LLMs writing about pre-computed analysis
rather than performing it.

## What this demonstrates

- End-to-end data-to-narrative pipeline architecture
- Targeted prompt engineering for consistent, structured LLM output
- Clean separation of concerns: aggregation, narration, and presentation are
  independent modules
- Jinja2 templating for reproducible, styled HTML output
- Local LLM integration via Ollama — no external API dependency

## How it works
```
work_orders.csv → aggregate.py → analysis dict
                                      ↓
                               narrate/llm.py → LLM calls (1 per section)
                                      ↓
                          templates/report.html → render.py → output/report.html
```

1. Synthetic work order data is generated across 5 failure categories and 2 sites
2. Aggregations are computed in Python (spend by category, period comparison, etc.)
3. Pre-computed summaries are passed to a local LLM, one prompt per report section
4. LLM returns natural language narratives grounded in the numbers
5. Jinja2 renders data and narratives into a styled HTML report

## Stack

| Component | Tool |
|---|---|
| LLM | Llama 3.2 via Ollama (local) |
| Templating | Jinja2 |
| Data generation | Python standard library |
| Aggregation | Python (csv, collections) |

## Setup

**Prerequisites:** Python 3.10+, [Ollama](https://ollama.com) installed and running
```bash
pip install jinja2 requests

ollama pull llama3.2:3b
```

## Usage
```bash
# Generate synthetic work order data
python data/generate_data.py

# Run the full pipeline
python main.py
```

Output is saved to `output/maintenance_report.html` — open in any browser.

## Project structure
```
maintenance-report-generator/
├── data/
│   └── generate_data.py      # synthetic work order generator
├── analysis/
│   └── aggregate.py          # aggregations: by category, site, equipment, period
├── narrate/
│   └── llm.py                # LLM calls, one prompt per report section
├── report/
│   └── render.py             # Jinja2 template renderer
├── templates/
│   └── report.html           # styled HTML template
├── output/                   # generated reports (not committed)
├── main.py                   # pipeline orchestrator
└── config.py                 # model and path settings
```

## Key design decisions

- **Aggregation before narration:** The LLM receives pre-computed summaries, not
  raw rows. This keeps prompts small, outputs consistent, and separates analytical
  logic from language generation.
- **One prompt per section:** Targeted prompts produce more reliable output than
  a single prompt generating the entire report.
- **Local LLM:** Entire pipeline runs offline. Swap `LLM_PROVIDER` in `config.py`
  to `"claude"` for higher quality output via the Anthropic API.
- **Static HTML output:** Reproducible, portable, no server required.