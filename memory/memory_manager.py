"""Memoria local y pequeña de comportamientos de Cryonix."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class MemoryManager:
    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path else Path.home() / ".cryonix" / "memory.json"
        self.data: dict[str, Any] = {
            "sessions": 0,
            "events_seen": {},
            "last_events": [],
            "last_dialogues": [],
        }
        self.load()
        self.data["sessions"] = int(self.data.get("sessions", 0)) + 1
        self.save()

    def load(self) -> None:
        try:
            if self.path.exists():
                raw = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    self.data.update(raw)
        except (OSError, json.JSONDecodeError):
            # Recuperación conservadora: iniciar memoria nueva si el JSON no se puede leer.
            pass

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(self.path)

    def record_event(self, event_id: str) -> None:
        counts = self.data.setdefault("events_seen", {})
        counts[event_id] = int(counts.get(event_id, 0)) + 1
        recent = self.data.setdefault("last_events", [])
        recent.append(event_id)
        del recent[:-30]
        self.save()

    def event_count(self, event_id: str) -> int:
        return int(self.data.get("events_seen", {}).get(event_id, 0))

    def record_dialogue(self, dialogue: str) -> None:
        recent = self.data.setdefault("last_dialogues", [])
        recent.append(dialogue)
        del recent[:-40]
        self.save()

    def recently_seen(self, event_id: str, window: int = 5) -> bool:
        return event_id in self.data.get("last_events", [])[-window:]
