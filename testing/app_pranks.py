"""Random app pranks for Cryonix on Windows."""
from __future__ import annotations
import os, random, sys, ctypes
from pathlib import Path

class AppPranks:
    def __init__(self):
        self.last_result = ""
        self.last_action = ""
        self._shortcuts = None

    def _start_menu_shortcuts(self):
        if self._shortcuts is not None: return self._shortcuts
        roots = [Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs", Path(os.environ.get("PROGRAMDATA", "")) / "Microsoft/Windows/Start Menu/Programs"]
        found = []
        ignored = ("uninstall", "uninstaller", "setup", "repair", "update", "readme")
        for root in roots:
            if root.exists():
                try:
                    for path in root.rglob("*.lnk"):
                        if not any(x in path.stem.lower() for x in ignored): found.append(path)
                        if len(found) >= 400: break
                except OSError: pass
        self._shortcuts = list(dict.fromkeys(found))
        return self._shortcuts

    def open_random(self):
        if sys.platform != "win32": self.last_result = "Disponible solo en Windows"; return False
        apps = self._start_menu_shortcuts()
        if not apps: self.last_result = "No encontré accesos directos del menú Inicio"; return False
        path = random.choice(apps)
        try:
            os.startfile(str(path))
            self.last_action, self.last_result = "open", f"ABRIENDO // {path.stem}"
            return True
        except OSError as exc:
            self.last_result = f"No se pudo abrir {path.stem}: {exc}"
            return False

    def close_random(self):
        if sys.platform != "win32": self.last_result = "Disponible solo en Windows"; return False
        user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
        own_pid, candidates = kernel32.GetCurrentProcessId(), []
        @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        def enum_proc(hwnd, _):
            if not user32.IsWindowVisible(hwnd): return True
            n = user32.GetWindowTextLengthW(hwnd)
            if n <= 0: return True
            title = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, title, n + 1)
            if not title.value.strip(): return True
            pid = ctypes.c_ulong()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value == own_pid: return True
            cls = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(hwnd, cls, 256)
            if cls.value in ("Shell_TrayWnd", "Progman", "WorkerW"): return True
            candidates.append((hwnd, title.value))
            return True
        user32.EnumWindows(enum_proc, 0)
        if not candidates: self.last_result = "No encontré ventanas abiertas"; return False
        hwnd, title = random.choice(candidates)
        user32.PostMessageW(hwnd, 0x0010, 0, 0)  # WM_CLOSE: cierre normal, permite preguntar por cambios sin guardar.
        self.last_action, self.last_result = "close", f"CERRANDO // {title[:48]}"
        return True

    def execute_random(self):
        return self.open_random() if random.choice((True, False)) else self.close_random()