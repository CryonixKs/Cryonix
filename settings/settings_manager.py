"""Configuración local de Cryonix.

La configuración vive en la carpeta del usuario, no dentro del repositorio.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULTS: dict[str, Any] = {
    "mischief_level": 1,
    "unexpected_behaviors": True,
    "glitch_frequency": 1.0,
    "dialogues_enabled": True,
    "camera_enabled": False,
}


class SettingsManager:
    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path else Path.home() / ".cryonix" / "settings.json"
        self.data = dict(DEFAULTS)
        self.load()

    def load(self) -> dict[str, Any]:
        try:
            if self.path.exists():
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self.data.update({k: v for k, v in loaded.items() if k in DEFAULTS})
        except (OSError, json.JSONDecodeError):
            pass
        try:
            level = int(self.data["mischief_level"])
        except (TypeError, ValueError):
            level = DEFAULTS["mischief_level"]
        try:
            frequency = float(self.data["glitch_frequency"])
        except (TypeError, ValueError):
            frequency = DEFAULTS["glitch_frequency"]
        self.data["mischief_level"] = max(0, min(4, level))
        self.data["glitch_frequency"] = max(0.1, min(3.0, frequency))
        for key in ("unexpected_behaviors", "dialogues_enabled", "camera_enabled"):
            if not isinstance(self.data.get(key), bool):
                self.data[key] = DEFAULTS[key]
        return dict(self.data)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(self.path)

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        if key not in DEFAULTS:
            raise KeyError(key)
        self.data[key] = value
        if key == "mischief_level":
            self.data[key] = max(0, min(4, int(value)))
        elif key == "glitch_frequency":
            self.data[key] = max(0.1, min(3.0, float(value)))
        elif key in ("unexpected_behaviors", "dialogues_enabled", "camera_enabled"):
            self.data[key] = bool(value)
        self.save()
