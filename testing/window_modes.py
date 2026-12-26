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
        self._assistant_hotkeys_registered = False
        self._pending_assistant_hotkey = None
        self._maximized = False
        if sys.platform == "win32":
            self._user32 = ctypes.WinDLL("user32", use_last_error=True)
            self._configure_api()
            self.refresh_window_handle()

    def refresh_window_handle(self):
        """Actualiza HWND después de pygame.display.set_mode(), que puede recrear la ventana."""
        if sys.platform != "win32":
            return False
        old = self.hwnd
        if old:
            if self._hotkey_registered:
                self._user32.UnregisterHotKey(old, 0xC709)
                self._hotkey_registered = False
            if self._assistant_hotkeys_registered:
                self._user32.UnregisterHotKey(old, 0xC710)
                self._user32.UnregisterHotKey(old, 0xC711)
                self._assistant_hotkeys_registered = False
        self.hwnd = None
        self._window_handle()
        if self.hwnd:
            # Ctrl+Alt+F9 permite recuperar el control aunque la ventana sea click-through.
            self._hotkey_registered = bool(self._user32.RegisterHotKey(
                self.hwnd, 0xC709, 0x0002 | 0x0001, 0x78
            ))
            # Ctrl+Alt+Space activa/desactiva escucha; Ctrl+Alt+F10 es pulsar-para-hablar.
            toggle_ok = self._user32.RegisterHotKey(self.hwnd, 0xC710, 0x0002 | 0x0001, 0x20)
            ptt_ok = self._user32.RegisterHotKey(self.hwnd, 0xC711, 0x0002 | 0x0001, 0x79)
            self._assistant_hotkeys_registered = bool(toggle_ok and ptt_ok)
        return bool(self.hwnd)

    def _configure_api(self):
        u, w = self._user32, ctypes.wintypes
        u.GetSystemMetrics.argtypes = [ctypes.c_int]
        u.GetSystemMetrics.restype = ctypes.c_int
        u.SetWindowPos.argtypes = [w.HWND, w.HWND, ctypes.c_int, ctypes.c_int,
                                   ctypes.c_int, ctypes.c_int, w.UINT]
        u.SetWindowPos.restype = w.BOOL
        u.ShowWindow.argtypes = [w.HWND, ctypes.c_int]
        u.ShowWindow.restype = w.BOOL
        u.ReleaseCapture.restype = w.BOOL
        u.SendMessageW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
        u.SendMessageW.restype = ctypes.c_ssize_t
        u.RegisterHotKey.argtypes = [w.HWND, ctypes.c_int, w.UINT, w.UINT]
        u.RegisterHotKey.restype = w.BOOL
        u.UnregisterHotKey.argtypes = [w.HWND, ctypes.c_int]
        u.UnregisterHotKey.restype = w.BOOL
        u.PeekMessageW.argtypes = [ctypes.POINTER(w.MSG), w.HWND, w.UINT, w.UINT, w.UINT]
        u.PeekMessageW.restype = w.BOOL
        u.GetForegroundWindow.restype = w.HWND
        getter = getattr(u, "GetWindowLongPtrW", u.GetWindowLongW)
        setter = getattr(u, "SetWindowLongPtrW", u.SetWindowLongW)
        getter.argtypes = [w.HWND, ctypes.c_int]
        getter.restype = ctypes.c_ssize_t
        setter.argtypes = [w.HWND, ctypes.c_int, ctypes.c_ssize_t]
        setter.restype = ctypes.c_ssize_t
        self._get_style, self._set_style = getter, setter

    def _window_handle(self):
        if sys.platform != "win32":
            return None
        try:
            import pygame
            self.hwnd = ctypes.wintypes.HWND(pygame.display.get_wm_info().get("window"))
        except Exception:
            pass
        return self.hwnd

    def place_compact(self, width=380, height=300):
        hwnd = self._window_handle()
        if not hwnd:
            return
        u = self._user32
        sw, sh = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
        u.SetWindowPos(hwnd, ctypes.wintypes.HWND(-1 if self.pinned else -2),
                       max(0, sw-width-24), max(0, sh-height-64), width, height, 0x0040)

    def set_pinned(self, enabled):
        self.pinned = bool(enabled)
        hwnd = self._window_handle()
        if hwnd:
            self._user32.SetWindowPos(hwnd, ctypes.wintypes.HWND(-1 if self.pinned else -2),
                                      0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040)


    def set_notification_topmost(self, enabled):
        """Eleva temporalmente la ventana para que la burbuja se vea sobre otras apps."""
        if sys.platform != "win32":
            return False
        hwnd = self._window_handle()
        if not hwnd:
            return False
        # No modifica self.pinned: el estado temporal no altera la preferencia del usuario.
        insert_after = ctypes.wintypes.HWND(-1 if (enabled or self.pinned) else -2)
        return bool(self._user32.SetWindowPos(
            hwnd, insert_after, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040
        ))

    def set_clickthrough(self, enabled):
        if sys.platform != "win32":
            self.clickthrough = False
            return False
        hwnd = self._window_handle()
        if not hwnd:
            return False
        if enabled and not self._hotkey_registered:
            # Nunca activar click-through si no existe una combinación global de recuperación.
            return False
        GWL_EXSTYLE, WS_EX_TRANSPARENT, WS_EX_LAYERED = -20, 0x20, 0x80000
        style = self._get_style(hwnd, GWL_EXSTYLE)
        if enabled:
            self._old_exstyle = style
            style |= WS_EX_TRANSPARENT | WS_EX_LAYERED
        else:
            style = self._old_exstyle if self._old_exstyle is not None else (style & ~(WS_EX_TRANSPARENT | WS_EX_LAYERED))
        self._set_style(hwnd, GWL_EXSTYLE, style)
        self.clickthrough = bool(enabled)
        return True

    def poll_global_hotkey(self):
        if sys.platform != "win32" or not self.hwnd:
            return False
        msg = ctypes.wintypes.MSG()
        found = self._user32.PeekMessageW(ctypes.byref(msg), self.hwnd, 0x0312, 0x0312, 0x0001)
        if not found:
            return False
        if msg.wParam == 0xC709:
            return True
        if msg.wParam == 0xC710:
            self._pending_assistant_hotkey = "toggle"
        elif msg.wParam == 0xC711:
            self._pending_assistant_hotkey = "push_to_talk"
        return False

    def poll_assistant_hotkeys(self):
        """Devuelve 'toggle', 'push_to_talk' o None para los atajos del asistente."""
        if self._pending_assistant_hotkey:
            pending, self._pending_assistant_hotkey = self._pending_assistant_hotkey, None
            return pending
        if sys.platform != "win32" or not self.hwnd:
            return None
        msg = ctypes.wintypes.MSG()
        found = self._user32.PeekMessageW(ctypes.byref(msg), self.hwnd, 0x0312, 0x0312, 0x0001)
        if not found:
            return None
        if msg.wParam == 0xC710:
            return "toggle"
        if msg.wParam == 0xC711:
            return "push_to_talk"
        return None

    def is_focused(self):
        if sys.platform != "win32":
            return True
        hwnd = self._window_handle()
        foreground = self._user32.GetForegroundWindow()
        # ctypes puede entregar HWND como int o como c_void_p según la versión.
        hwnd_value = getattr(hwnd, "value", hwnd)
        foreground_value = getattr(foreground, "value", foreground)
        return bool(hwnd_value and foreground_value == hwnd_value)


    def minimize(self):
        hwnd = self._window_handle()
        if hwnd and sys.platform == "win32":
            self._user32.ShowWindow(hwnd, 6)  # SW_MINIMIZE

    def toggle_maximize(self):
        hwnd = self._window_handle()
        if not hwnd or sys.platform != "win32":
            return
        # SW_MAXIMIZE / SW_RESTORE funcionan también con ventanas sin marco.
        if self._maximized:
            self._user32.ShowWindow(hwnd, 9)
            self._maximized = False
        else:
            self._user32.ShowWindow(hwnd, 3)
            self._maximized = True

    def begin_drag(self):
        hwnd = self._window_handle()
        if hwnd and sys.platform == "win32":
            self._user32.ReleaseCapture()
            self._user32.SendMessageW(hwnd, 0x00A1, 2, 0)  # WM_NCLBUTTONDOWN / HTCAPTION

    def close(self):
        if sys.platform == "win32":
            hwnd = self._window_handle()
            if hwnd:
                if self._hotkey_registered:
                    self._user32.UnregisterHotKey(hwnd, 0xC709)
                    self._hotkey_registered = False
                if self._assistant_hotkeys_registered:
                    self._user32.UnregisterHotKey(hwnd, 0xC710)
                    self._user32.UnregisterHotKey(hwnd, 0xC711)
                    self._assistant_hotkeys_registered = False
            self.set_clickthrough(False)
            self.set_pinned(False)
