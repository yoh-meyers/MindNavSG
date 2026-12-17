# MindNav SG

## 1 - Run Locally

```bash
python -m http.server 8000 --directory public
```

Website will be accessible at http://127.0.0.1:8000 .

## 2 - Development

Should you want to extend functionality.

### 2.1 - Setup

Setup a Python virtual environment and install necessary dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2.2 - Re-run Data Fetch & Translations

Code assumes that you have Ollama running the **translategemma:4b** model locally.

To re-run generation of the `public/services.json` file: `python scripts/build_static.py`

### 2.3 - Linting

To keep the Python code clean, you can run:

```bash
ruff check --fix
ruff format
```
