# Changelog

## 0.3.0 — 2026-12-22

- **Claude Opus 5.6, Sonnet 5.6 and Fable 5.2**: prices added, so estimates and `max_cost` work with them. The default model
  is still `claude-opus-5-5`. Without `effort`, Sonnet 5.6 runs at `medium` (Sonnet 5.5, at `high`): set it in the task.
- **Answers that never match the schema** (`schema_enforcement_failed`, a normal 200 on the 5.6 models) no longer pass as
  good: direct mode asks once more, and otherwise they go to `_review/`. So does any stop reason that is not a normal end.
- **A spending limit no longer fails silently on a model without a price.** Every request counted as $0, so `max_cost` was
  never reached. Now, with a limit and no price, nothing is launched (command line and MCP).
- Fixed the cache price of `claude-sonnet-5-5` ($0.10 per million tokens, not $0.20): costs were a little high.
- **Realistic cost estimates.** The system prompt is counted once at full price and at the cache price after that
  (it used to be charged in full on every file), and the output is bounded by each file's own part (it used to be
  the whole input). Each finished file records its real cost in `history.jsonl` (next to the API key, or in
  `PROMPTBATCH_HISTORY`); with 3 or more files of the same task and model, the estimate uses that real cost per token.
  The previous formula was about 5 times too high on real jobs.
- The CLI and the MCP `launch` show the price in direct and in batch mode, and what the estimate is based on.

## 0.2.0 — 2026-10-26

First public release.

- **Everything in English**: code, messages, README (with a Spanish version, `README.es.md`), skill and example task.
- **MCP tools renamed**: `lanzar` → `launch` (modes `estimate`, `direct`, `batch`) and `consultar` → `status`; the
  resource `promptbatch://tareas` → `promptbatch://tasks`. Arguments: `task`, `inputs`, `output`, `mode`, `limit`,
  `max_cost`, `variables`, `context`, `model`.
- **The MCP server needs `max_cost` to spend**: `direct` and `batch` modes don't start without it.
- **Placeholders** `{{content}}` and `{{name}}`. The 0.1 ones, `{{contenido}}` and `{{nombre}}`, still work.
- **Checks**: `non-empty` (the 0.1 name, `no-vacio`, still works).
- **Results to review** go to `_review/`. Files in a `_revisar/` folder of 0.1 still count as done.
- **`.meta/` and `.batch.json` use English keys**; the 0.1 ones are still read.
- **Prices**: `claude-fable-5` added, and the higher price of `claude-haiku-5-5` above 100,000 input tokens. Estimates
  are now computed request by request.
- `promptbatch --version`.
- Requires `anthropic>=2.3`.
- Continuous integration (tests and lint on Python 3.11 to 3.13) and automatic publishing to PyPI, with its tag and
  GitHub release, when the version in `pyproject.toml` changes on `main`.

## 0.1.0 — 2026-10-19

First version (private): tasks in Markdown, direct and batch runs, checks, spending limits, server tools, attached
images and MCP server.
