"""Configuración local de Cryonix."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULTS: dict[str, Any] = {
    "mischief_level": 1,
    "unexpected_behaviors": True,
    "glitch_frequency": 1.0,
    "dialogues_enabled": True,
    "voice_enabled": False,
    "camera_enabled": False,
    "spotify_enabled": True,
    "visual_glitch_level": 1,
    "event_frame_skip": True,
    "event_iris_escape": True,
    "event_expression_desync": True,
    "event_temporal_desync": True,
    "event_stare": True,
    "compact_mode": False,
    "compact_pinned": False,
    "compact_clickthrough": False,
    "eye_theme": "vigilia",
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
        # Compatibilidad: instalaciones anteriores guardaban el tema base como "original".
        if self.data.get("eye_theme") == "original":
            self.data["eye_theme"] = "anomaly"
        for key, maximum in (("mischief_level", 4), ("visual_glitch_level", 2)):
            try:
                self.data[key] = max(0, min(maximum, int(self.data[key])))
            except (TypeError, ValueError):
                self.data[key] = DEFAULTS[key]
        try:
            self.data["glitch_frequency"] = max(0.1, min(3.0, float(self.data["glitch_frequency"])))
        except (TypeError, ValueError):
            self.data["glitch_frequency"] = DEFAULTS["glitch_frequency"]
        if self.data.get("eye_theme") not in ("anomaly", "vigilia", "angel", "relojero", "glitch"):
            self.data["eye_theme"] = DEFAULTS["eye_theme"]
        for key, default in DEFAULTS.items():
            if isinstance(default, bool) and not isinstance(self.data.get(key), bool):
                self.data[key] = default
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
        if key == "mischief_level":
            value = max(0, min(4, int(value)))
        elif key == "visual_glitch_level":
            value = max(0, min(2, int(value)))
        elif key == "glitch_frequency":
            value = max(0.1, min(3.0, float(value)))
        elif key == "eye_theme":
            if value == "original":
                value = "anomaly"
            if value not in ("anomaly", "vigilia", "angel", "relojero", "glitch"):
                raise ValueError("eye_theme debe ser anomaly, vigilia, angel, relojero o glitch")
        elif isinstance(DEFAULTS[key], bool):
            value = bool(value)
        self.data[key] = value
        self.save()
