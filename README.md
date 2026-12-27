# Autonomous AI Testing Agent

A structured planner that executes supported local browser actions and records evidence.

An independent quality engineering portfolio demonstration.

## Requirements

Python 3.11 or newer.

## Setup

Create and activate a virtual environment, then install dependencies.

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python -m playwright install chromium
python agent.py "Add Travel Mug to the cart and verify"
python -m pytest
```

## Project files

- `agent.py`
- `demo.py`
- `llm.py`
- `requirements.txt`
- `shop.py`
- `test_agent.py`

## Notes

The local shop is bundled in `shop.py` so this repository runs independently.

Optional model integration uses `OPENAI_API_KEY` and `OPENAI_MODEL` environment variables. Local mode works without them.

Review the proposed plan at the prompt before executing it. Evidence is saved under `reports/`.
