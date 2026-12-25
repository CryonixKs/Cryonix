"""Estado persistente del evento HOSTILE TAKEOVER para la build de pruebas."""
from __future__ import annotations
import json
from pathlib import Path

class HostileTakeover:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.data = {"armed": True, "angry": False, "close_attempts": 0}
        self._load()

    def _load(self):
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                self.data.update({k: raw[k] for k in self.data if k in raw})
        except (OSError, json.JSONDecodeError):
            pass

    def _save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(self.path)

    @property
    def angry(self) -> bool:
        return bool(self.data.get("angry", False))

    def arm(self):
        self.data.update({"armed": True, "angry": False, "close_attempts": 0})
        self._save()

    def handle_close_attempt(self) -> bool:
        """True = cerrar; False = primer intento interceptado con una broma visual."""
        if not self.data.get("armed", True):
            return True
        attempts = int(self.data.get("close_attempts", 0))
        if attempts == 0:
            self.data.update({"close_attempts": 1, "angry": True})
            self._save()
            return False
        self.data["armed"] = False
        self._save()
        return True

    def apologize(self):
        self.data.update({"armed": False, "angry": False, "close_attempts": 0})
        self._save()
