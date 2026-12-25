"""Notificaciones flotantes independientes para Cryonix (Windows/Tkinter)."""
import sys
import time
import tkinter as tk
import ctypes


class NotificationOverlay:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.window = tk.Toplevel(self.root)
        self.window.withdraw()
        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)
        self.bg = "#010203"
        try:
            self.window.wm_attributes("-transparentcolor", self.bg)
        except tk.TclError:
            pass
        self.width, self.height = 350, 88
        sw = self.window.winfo_screenwidth()
        self.window.geometry(f"{self.width}x{self.height}+{max(8, sw-self.width-24)}+28")
        self.canvas = tk.Canvas(
            self.window, width=self.width, height=self.height,
            bg=self.bg, highlightthickness=0, bd=0
        )
        self.canvas.pack(fill="both", expand=True)
        self.current_text = None
        self.expires = 0.0
        self.visible = False
        self._apply_no_activate()

    def _apply_no_activate(self):
        if sys.platform != "win32":
            return
        try:
            self.window.update_idletasks()
            hwnd = self.window.winfo_id()
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            get_long = getattr(user32, "GetWindowLongPtrW", user32.GetWindowLongW)
            set_long = getattr(user32, "SetWindowLongPtrW", user32.SetWindowLongW)
            get_long.argtypes = [ctypes.c_void_p, ctypes.c_int]
            get_long.restype = ctypes.c_ssize_t
            set_long.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_ssize_t]
            set_long.restype = ctypes.c_ssize_t
            exstyle = get_long(hwnd, -20)
            # Tool window + no activate. Avoid WS_EX_TRANSPARENT here:
            # it can interfere with painting of layered Tk windows on Windows.
            exstyle |= 0x00000080 | 0x08000000
            set_long(hwnd, -20, exstyle)
            user32.SetWindowPos(
                ctypes.c_void_p(hwnd), ctypes.c_void_p(-1), 0, 0, 0, 0,
                0x0001 | 0x0002 | 0x0004 | 0x0010
            )
        except Exception:
            pass

    def show(self, message, remaining=4.8):
        if not message:
            self.hide()
            return
        if message != self.current_text:
            self.current_text = message
            self.expires = time.time() + max(0.5, remaining)
            self._draw(message)
        elif not self.visible:
            self.expires = time.time() + max(0.5, remaining)
        if not self.visible:
            self.window.deiconify()
            self.window.lift()
            self.visible = True
            self._apply_no_activate()

    def _draw(self, message):
        c = self.canvas
        c.delete("all")
        # Tarjeta violeta translúcida con borde neón y cola de diálogo.
        c.create_rectangle(5, 4, 344, 78, fill="#0c071d", outline="#a85cff", width=2)
        c.create_line(18, 5, 105, 5, fill="#23dfff", width=2)
        c.create_text(
            18, 17, anchor="w", text="◈  CRYONIX  //  NOTIFICACIÓN",
            fill="#d3a2ff", font=("Consolas", 9, "bold")
        )
        words, lines, current = message.split(), [], ""
        for word in words:
            test = (current + " " + word).strip()
            if len(test) > 42 and current:
                lines.append(current)
                current = word
            else:
                current = test
        if current:
            lines.append(current)
        c.create_text(
            18, 42, anchor="nw", text="\n".join(lines[:2]),
            fill="#f4edff", font=("Consolas", 10, "bold"), width=310
        )
        c.create_polygon(165, 78, 184, 78, 174, 87, fill="#0c071d", outline="#a85cff")

    def update(self, focused=False):
        try:
            if focused or time.time() >= self.expires:
                self.hide()
            self.root.update_idletasks()
            self.root.update()
        except tk.TclError:
            pass

    def hide(self):
        if self.visible:
            self.window.withdraw()
            self.visible = False
            self.current_text = None

    def close(self):
        try:
            self.root.destroy()
        except tk.TclError:
            pass
