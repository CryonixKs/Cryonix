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
            # Una configuración dañada no debe impedir que Cryonix arranque.
            pass
        self.data["mischief_level"] = max(0, min(4, int(self.data["mischief_level"])))
        self.data["glitch_frequency"] = max(0.1, min(3.0, float(self.data["glitch_frequency"])))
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
        self.load()
        self.save()
