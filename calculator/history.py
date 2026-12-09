"""JSON-backed calculation history."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import TypedDict


class HistoryEntry(TypedDict):
    expression: str
    result: str
    timestamp: str


class HistoryStorageError(OSError):
    """Raised when calculation history cannot be read or written."""


class CalculationHistory:
    """Load, append, and clear a small local calculation history."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or Path(__file__).with_name("history.json")

    def load(self) -> list[HistoryEntry]:
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise HistoryStorageError(f"Unable to read history: {error}") from error
        if not isinstance(data, list) or not all(self._is_entry(item) for item in data):
            raise HistoryStorageError("History file has an invalid format")
        return data

    def add(self, expression: str, result: str) -> HistoryEntry:
        entry: HistoryEntry = {
            "expression": expression,
            "result": result,
            "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        entries = self.load()
        entries.insert(0, entry)
        try:
            self.path.write_text(
                json.dumps(entries[:100], indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except OSError as error:
            raise HistoryStorageError(f"Unable to save history: {error}") from error
        return entry

    def clear(self) -> None:
        try:
            if self.path.exists():
                self.path.unlink()
        except OSError as error:
            raise HistoryStorageError(f"Unable to clear history: {error}") from error

    @staticmethod
    def _is_entry(value: object) -> bool:
        return (
            isinstance(value, dict)
            and isinstance(value.get("expression"), str)
            and isinstance(value.get("result"), str)
            and isinstance(value.get("timestamp"), str)
        )
