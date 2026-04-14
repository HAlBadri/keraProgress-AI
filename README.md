# KeraProgress-AI

Pentacam **progression** helper: four PDF slots (OD/OS × baseline/follow-up), extraction of Kmax (anterior / Topometric), Asti, and Dünnste Stelle, **Δ** values after confirmation, and **G-BA-style** CXL progression flags.

**Important:** This project is **not for clinical use** as-is; it is intended for **demo and development**. Compliance notes in `docs/compliance/` are **informational only**, not certification or legal advice. See **[DISCLAIMER.md](DISCLAIMER.md)** before use.

## Setup

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e ".[ocr]"
```

Install [Tesseract](https://github.com/tesseract-ocr/tesseract) with `deu` (+ optional `eng`) for OCR on scans.

```bash
sudo apt-get install tesseract-ocr tesseract-ocr-deu
```

## Run

**Streamlit Dashboard (4-slot drag-and-drop UI):**

```bash
.venv/bin/streamlit run kera_progress/llm_dashboard.py
```

### LLM-based extraction (vision)

Vision extraction can use any of these configurations:

| Credentials | Purpose |
|-------------|---------|
| `OPENAI_API_KEY` | [OpenAI](https://platform.openai.com/) API (official base URL is used automatically). |
| `ANTHROPIC_API_KEY` | [Anthropic](https://www.anthropic.com/) Claude API. |
| `OPENAI_COMPAT_API_KEY` and `OPENAI_COMPAT_BASE_URL` | Any **OpenAI-SDK-compatible** HTTPS endpoint (corporate gateway, hosted OpenAI-compatible stack, etc.). Set the base URL to whatever your provider documents—often it includes a path prefix such as `/v1/`. |

With the default provider selection (`auto` in the `llm_extract` CLI), the code picks the first option that is fully configured, in this order: OpenAI-compatible pair, then OpenAI, then Anthropic.

```bash
export OPENAI_API_KEY="sk-..."
# or
export ANTHROPIC_API_KEY="sk-ant-..."
# or
export OPENAI_COMPAT_API_KEY="..."
export OPENAI_COMPAT_BASE_URL="https://your-gateway.example.com/v1/"
```

---


### Web Dashboard (4 Drag-and-Drop Fields)

Launch the Streamlit dashboard with 4 upload slots (OD/OS × Baseline/Current):

```bash
streamlit run kera_progress/llm_dashboard.py
```

Features:
- 🔵 Right Eye (OD): Baseline + Current upload
- 🟢 Left Eye (OS): Baseline + Current upload
- 📊 Automatic extraction of all 7 fields per PDF
- 📈 Progression analysis (ΔK Max, ΔAsti, ΔDünnste Stelle)
