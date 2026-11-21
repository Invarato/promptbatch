"""What each file really cost, so the estimate learns from earlier runs.

Why: without history, the estimate charged the whole system prompt at full price on every file (with caching it is
paid in full only once) and assumed the output was as long as the whole input. With real tasks it came out about 5
times too high. Each finished file adds one line to `history.jsonl` (next to the API key, outside any repository);
once a task and model have MIN_SAMPLES files, the estimate uses their real cost per token.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

MIN_SAMPLES = 3
# A history written before the English release used Spanish keys and file name: it is still read.
_LEGACY = {"tarea": "task", "modelo": "model", "coste_usd": "cost_usd", "tokens_usuario": "own_tokens"}


def _folder() -> Path:
    key = os.environ.get("PROMPTBATCH_KEY_FILE")
    return Path(key).expanduser().parent if key else Path("~/.config/promptbatch").expanduser()


def path() -> Path:
    if os.environ.get("PROMPTBATCH_HISTORY"):
        return Path(os.environ["PROMPTBATCH_HISTORY"]).expanduser()
    return _folder() / "history.jsonl"


def record(meta: dict, own_tokens: int | None) -> None:
    """One line per file. A failure to write never stops the run."""
    if not own_tokens:
        return  # without the estimated own part there is nothing to compare (e.g. launched without estimating)
    row = {
        k: meta.get(k)
        for k in (
            "task",
            "model",
            "batch",
            "input_tokens",
            "output_tokens",
            "cache_write_tokens",
            "cache_read_tokens",
            "cost_usd",
        )
    }
    row["own_tokens"] = own_tokens
    try:
        p = path()
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _rows():
    files = [path()]
    if not os.environ.get("PROMPTBATCH_HISTORY"):
        files.append(_folder() / "historial.jsonl")
    for f in files:
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            yield {_LEGACY.get(k, k): v for k, v in r.items()}


def cost_per_token(task: str, model: str, batch: bool) -> tuple[float, int] | None:
    """USD per token of each file's own part (everything but the system prompt), measured for that task and model.

    Batch runs cost half: rows are normalized to the requested mode. Returns (cost, samples) or None.
    """
    cost = tokens = 0.0
    n = 0
    for r in _rows():
        if r.get("task") != task or r.get("model") != model or not r.get("cost_usd") or not r.get("own_tokens"):
            continue
        was_batch = bool(r.get("batch"))
        cost += r["cost_usd"] * (1 if was_batch == batch else (2 if was_batch else 0.5))
        tokens += r["own_tokens"]
        n += 1
    return (cost / tokens, n) if n >= MIN_SAMPLES and tokens else None
