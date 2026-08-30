# AI Agent Instructions — MetrIQ / SIH 26034

Read `README.md` before making changes.

## Non-negotiable Architecture

- `app.py` is the Streamlit presentation & workflow layer.
- `rules/rules_engine.py` & `rules/v1_0/rules.json` form the versioned, deterministic compliance layer.
- Do NOT move legal decision logic into an LLM prompt.
- AI & Computer Vision extract evidence and bounding boxes; rules compute statutory compliance (**PASS**, **FAIL**, **REVIEW**).
- Preserve the built-in offline demo fallback (`demo_data.py`) so the system remains 100% demoable without external API keys.

## Safety & Legal Accuracy

- MetrIQ is an AI-assisted screening tool, not an autonomous legal decision system.
- Every legal rule must map to official Department of Consumer Affairs (DoCA) citations under the Legal Metrology (Packaged Commodities) Rules, 2011.
- Store rule IDs, legal sources, applicability, conditions, exceptions, and severity.
- If physical font height or quantity measurements cannot be reliably inferred from a photograph, return **REVIEW** with explicit caveat: *"Physical verification required"*.

## Development & Handoff Workflow

1. Inspect existing files before editing.
2. Maintain modular separation (`cv_engine.py`, `ocr_engine.py`, `extraction_engine.py`, `evidence.py`, `report_generator.py`, `database.py`).
3. Never commit API keys, `.env` files, or secrets.
4. Run `python -m unittest discover -s tests -p "test_*.py"` to verify tests pass.
5. Update `README.md` whenever architecture, dependencies, or commands change.
