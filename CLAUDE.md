# HIT-WIT

Recreation of a school project: a word-guessing game originally written in Turbo Pascal (1990s).
Source material: `docs/original/hit-wit-design-doc.pdf` (scanned design doc, no source code).

## Stack
- Python, Streamlit UI, shared by URL.
- Game rules live in a pure-Python package with NO Streamlit imports. The UI only calls it.
- Tests first (pytest). Run: `pytest`.

## Process: AI-DLC
- Inception: `docs/inception/` (intent, requirements, units, stories). Stop for human approval at the end of each phase.
- Construction: one unit at a time, as short bolts. Design, test, code, review.
- Record decisions as ADRs. Keep terms in `GLOSSARY.md`.

## Rules
- Git identity is personal: remote uses the `github.com-HarmeetSokhi` SSH alias. Never use the work account.
- Do not commit, push or deploy unless the user asks.
- Reports: short sentences, tables.
