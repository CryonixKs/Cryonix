"""Modos de ventana de la build experimental (Windows con fallback seguro)."""
from __future__ import annotations
import ctypes
import ctypes.wintypes
import sys

class WindowModes:
    def __init__(self):
        self.hwnd = None
        self.pinned = False
        self.clickthrough = False
        self._old_exstyle = None
        self._hotkey_registered = False
        if sys.platform == "win32":
            self._user32 = ctypes.windll.user32
            self._refresh_handle()
            if self.hwnd:
                # Ctrl+Alt+F9 permite recuperar el control aunque la ventana sea click-through.
                self._hotkey_registered = bool(self._user32.RegisterHotKey(self.hwnd, 0xC709, 0x0002 | 0x0001, 0x78))

    def _refresh_handle(self):
        if sys.platform == "win32":
            try:
                self.hwnd = ctypes.windll.user32.GetForegroundWindow()
            except Exception:
                self.hwnd = None

    def _window_handle(self):
        if sys.platform != "win32":
            return None
        try:
            import pygame
            self.hwnd = pygame.display.get_wm_info().get("window")
        except Exception:
            pass
        return self.hwnd

    def place_compact(self, width=380, height=300):
        hwnd = self._window_handle()
        if not hwnd:
            return
        u = self._user32
        sw, sh = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
        u.SetWindowPos(hwnd, -1 if self.pinned else -2, max(0, sw-width-24), max(0, sh-height-64),
                       width, height, 0x0040)

    def set_pinned(self, enabled):
        self.pinned = bool(enabled)
        hwnd = self._window_handle()
        if hwnd:
            self._user32.SetWindowPos(hwnd, -1 if self.pinned else -2, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040)

    def set_clickthrough(self, enabled):
        if sys.platform != "win32":
            self.clickthrough = False
            return False
        hwnd = self._window_handle()
        if not hwnd:
            return False
        GWL_EXSTYLE, WS_EX_TRANSPARENT, WS_EX_LAYERED = -20, 0x20, 0x80000
        style = self._user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        if enabled:
            self._old_exstyle = style
            style |= WS_EX_TRANSPARENT | WS_EX_LAYERED
        else:
            style = self._old_exstyle if self._old_exstyle is not None else (style & ~(WS_EX_TRANSPARENT | WS_EX_LAYERED))
        self._user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
        self.clickthrough = bool(enabled)
        return True

    def poll_global_hotkey(self):
        if sys.platform != "win32" or not self.hwnd:
            return False
        msg = ctypes.wintypes.MSG()
        found = self._user32.PeekMessageW(ctypes.byref(msg), self.hwnd, 0x0312, 0x0312, 0x0001)
        return bool(found and msg.wParam == 0xC709)

    def is_focused(self):
        if sys.platform != "win32":
            return True
        hwnd = self._window_handle()
        return bool(hwnd and self._user32.GetForegroundWindow() == hwnd)

    def close(self):
        if sys.platform == "win32" and self._hotkey_registered:
            self._user32.UnregisterHotKey(self.hwnd, 0xC709)
            self._hotkey_registered = False
        self.set_clickthrough(False)
        self.set_pinned(False)
