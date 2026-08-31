# QCaaS Library Data Extraction

A LangGraph-based pipeline that extracts structured, evidence-grounded data about quantum **libraries** from research PDFs into a local `.xlsx` workbook. Shares its runtime architecture (locate → extract → validate → assemble, with per-document checkpoint/resume) with the sibling [qcaass-toolchain-data-extraction](../qcaass-toolchain-data-extraction) pipeline — see that repo's README and `data_extraction_flow-blue-print.md` for the full architecture writeup; only the schema, prompts, and workbook layout differ here.

Part of a five-repo workspace; consumes PDFs of papers included by [qcaass-data-processing](../qcaass-data-processing) / [qcaass-matching](../qcaass-matching).

## Categories

Nine sections drive the locate prompt, extraction fallbacks, and workbook sheets: `identity`, `classification`, `implementation`, `ir_compilation`, `qaas`, `interop`, `execution`, `evaluation`, `limitations`.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

`.env`:
```env
GOOGLE_API_KEY=...
OPENAI_API_KEY=...

FLASH_MODEL=google_genai:gemini-3.5-flash
STRONG_MODEL=openai:gpt-5.4-2026-03-05
SHORT_DOC_TOKEN_THRESHOLD=10000
REANCHOR_THRESHOLD=85
MIN_QUOTE_WORDS=4
MAX_RETRIES_PER_CATEGORY=1
CONCURRENCY=5
OUT_DIR=runs/latest
MAX_API_RETRIES=6
```

## Running

```bash
# Estimate cost before a large run
python -m qcaass_library_extraction output.xlsx --dir data/ --estimate

# Run (default: resume from checkpoints, concurrency=5)
python -m qcaass_library_extraction output.xlsx --dir data/

# Reprocess only failed docs
python -m qcaass_library_extraction output.xlsx --dir data/ --rerun status:failed

# Reprocess everything
python -m qcaass_library_extraction output.xlsx --dir data/ --rerun all
```

## Output

`output.xlsx` has ten sheets: a `libraries` summary (one row per paper, with per-section NR counts), one sheet per codebook section (identity + II–IX), and a `validation_errors` audit sheet. All evidence quotes are validated as verbatim substrings of the source at extraction time.

Checkpoints (one JSON per finished document) and `manifest.jsonl` (one line per attempt) live under `runs/<out-dir>/`, enabling crash-safe resume — rerun the same command and only unfinished documents are processed.
