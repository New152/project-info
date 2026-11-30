"""Local JSON persistence for the station-search history."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

HISTORY_FILE = Path(os.environ.get("RADIO_HISTORY_FILE", Path(__file__).with_name("historique.json")))


def charger_radios() -> list:
    """Load the saved history, returning an empty list if it is absent or invalid."""
    try:
        with HISTORY_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []
    return data if isinstance(data, list) else []


def sauvegarder_radios(elements: list) -> bool:
    """Atomically save a list of history entries; return False on write errors."""
    if not isinstance(elements, list):
        return False

    temp_name = None
    try:
        HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=HISTORY_FILE.parent,
            prefix=f".{HISTORY_FILE.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_name = file.name
            json.dump(elements, file, indent=2, ensure_ascii=False)
            file.write("\n")
        os.replace(temp_name, HISTORY_FILE)
        return True
    except OSError:
        if temp_name:
            try:
                os.unlink(temp_name)
            except OSError:
                pass
        return False


# Backward-compatible aliases for callers using the earlier generic names.
charger = charger_radios
sauvegarder = sauvegarder_radios
