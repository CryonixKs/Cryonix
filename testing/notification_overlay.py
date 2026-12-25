"""Notificaciones flotantes independientes para Cryonix (Windows/Tkinter)."""
import sys
import time
import random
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
        self.x = max(8, sw - self.width - 24)
        self.y = 28
        self.window.geometry(f"{self.width}x{self.height}+{self.x}+{self.y}")
        self.canvas = tk.Canvas(
            self.window, width=self.width, height=self.height,
            bg=self.bg, highlightthickness=0, bd=0
        )
        self.canvas.pack(fill="both", expand=True)

        self.current_text = None
        self.expires = 0.0
        self.visible = False
        self.animation = "hidden"
        self.animation_started = 0.0
        self.animation_duration = 0.24
        self.theme = "original"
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
            # Tool window + no activate. No WS_EX_TRANSPARENT: can break Tk painting.
            exstyle |= 0x00000080 | 0x08000000
            set_long(hwnd, -20, exstyle)
            user32.SetWindowPos(
                ctypes.c_void_p(hwnd), ctypes.c_void_p(-1), 0, 0, 0, 0,
                0x0001 | 0x0002 | 0x0004 | 0x0010
            )
        except Exception:
            pass

    def set_theme(self, theme):
        self.theme = theme if theme in ("original", "vigilia", "angel", "relojero", "glitch") else "original"

    def show(self, message, remaining=4.8):
        if not message:
            self.hide()
            return

        changed = message != self.current_text
        if changed:
            self.current_text = message
            self._draw(message, offset=24, glitch=1.0)
        self.expires = time.time() + max(0.5, remaining)

        if not self.visible:
            self.window.deiconify()
            self.window.lift()
            self.visible = True
            self._apply_no_activate()

        # A new message arriving during the exit animation re-enters cleanly.
        if changed or self.animation in ("hidden", "exiting"):
            self.animation = "entering"
            self.animation_started = time.time()
            self.animation_duration = 0.24

    def _draw(self, message, offset=0, glitch=0.0):
        if any("\uac00" <= c <= "\ud7a3" for c in message):
            family = "Malgun Gothic"
        elif any("\u3040" <= c <= "\u30ff" for c in message):
            family = "Yu Gothic UI"
        elif any("\u4e00" <= c <= "\u9fff" for c in message):
            family = "Microsoft YaHei UI"
        else:
            family = "Consolas"
        c = self.canvas
        c.delete("all")
        x = 5 + int(offset)
        angel = self.theme == "angel"
        bg, edge = ("#fffaf0", "#d5ad55") if angel else ("#0c071d", "#a85cff")
        accent, heading, body = ("#f1d58b", "#98742e", "#59451f") if angel else ("#23dfff", "#d3a2ff", "#f4edff")
        if self.theme == "relojero":
            bg, edge, accent, heading, body = "#1c120a", "#b07e3a", "#ffd890", "#d6a452", "#f6e4c4"
        elif self.theme == "glitch":
            bg, edge, accent, heading, body = "#050712", "#00ffc8", "#ff28aa", "#00ffc8", "#e1fffa"
        c.create_rectangle(x, 4, x + 339, 78, fill=bg, outline=edge, width=2)
        c.create_line(x + 13, 5, x + 100, 5, fill=accent, width=2)
        c.create_text(x + 13, 17, anchor="w", text="✧  CRYONIX  //  NOTIFICACIÓN", fill=heading, font=("Consolas", 9, "bold"))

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
            x + 13, 42, anchor="nw", text="\n".join(lines[:2]),
            fill=body, font=(family, 10, "bold"), width=310
        )
        c.create_polygon(
            x + 160, 78, x + 179, 78, x + 169, 87,
            fill="#0c071d", outline="#a85cff"
        )

        # ANGEL sustituye los fragmentos por destellos suaves.
        if angel:
            for i in range(4):
                sx = x + 245 + ((i * 31 + int(time.time() * 18)) % 80)
                sy = 12 + (i * 13) % 55
                c.create_line(sx-4, sy, sx+4, sy, fill=accent, width=1)
                c.create_line(sx, sy-4, sx, sy+4, fill=accent, width=1)
        elif glitch > 0.05:
            for _ in range(2 + int(glitch * 5)):
                yy = random.randint(8, 72)
                hh = random.randint(1, max(2, int(3 + glitch * 5)))
                dx = random.randint(-int(13 * glitch), int(13 * glitch))
                color = random.choice(("#23dfff", "#ff35b5", "#a85cff"))
                c.create_rectangle(
                    max(0, x + dx), yy, min(self.width, x + 65 + dx), yy + hh,
                    fill=color, outline=""
                )

    def _animate(self, now):
        if self.animation == "entering":
            p = min(1.0, max(0.0, (now - self.animation_started) / self.animation_duration))
            # Entrada rápida con pequeños cortes antes de estabilizarse.
            eased = 1.0 - (1.0 - p) ** 3
            offset = int(24 * (1.0 - eased))
            glitch = (1.0 - p) * (0.55 + 0.45 * abs(random.uniform(-1, 1)))
            self._draw(self.current_text or "", offset, glitch)
            if p >= 1.0:
                self.animation = "shown"
                self._draw(self.current_text or "")
        elif self.animation == "exiting":
            p = min(1.0, max(0.0, (now - self.animation_started) / self.animation_duration))
            offset = -int(22 * p)
            # Dos cortes finales y una breve desaparición intermitente.
            glitch = (0.35 + 0.65 * p)
            self._draw(self.current_text or "", offset, glitch)
            if p >= 1.0:
                self.window.withdraw()
                self.visible = False
                self.current_text = None
                self.animation = "hidden"

    def update(self, focused=False):
        try:
            now = time.time()
            if self.visible and (focused or now >= self.expires):
                self.hide()
            self._animate(now)
            self.root.update_idletasks()
            self.root.update()
        except tk.TclError:
            pass

    def hide(self):
        # La salida es animada; llamadas repetidas no reinician el temporizador.
        if self.visible and self.animation != "exiting":
            self.animation = "exiting"
            self.animation_started = time.time()
            self.animation_duration = 0.20

    def close(self):
        try:
            self.root.destroy()
        except tk.TclError:
            pass
