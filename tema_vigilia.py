"""Tema VIGILIA // BLACK PROTOCOL: ojo de vigilancia digital.

Prueba: python tema_vigilia.py  (ESPACIO parpadear, X Protocolo Negro, 1 scan, 2 breach, 3 arranque)
"""
import math
import random

import pygame

NOMBRE = "VIGILIA"
DURACION = 7.0                      # segundos del Protocolo Negro
ANIMS = {"scan": 3.5, "breach": 3.0, "boot": 4.0}
FONDO, VIOLETA, VIOLETA_OSC = (6, 0, 14), (176, 82, 255), (62, 24, 104)
VERDE, VERDE_OSC, BLANCO = (64, 255, 150), (20, 100, 72), (240, 222, 255)
HEX = "0123456789ABCDEF"


def tono(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def degradado(w, h, fuera, dentro, pasos=40):
    """Degradado radial suave: se pinta en pequeño y se amplía."""
    s = pygame.Surface((128, 128), pygame.SRCALPHA)
    s.fill(fuera)
    for i in range(pasos):
        k = i / (pasos - 1)
        pygame.draw.circle(s, tono(fuera, dentro, k * k * (3 - 2 * k)), (64, 64), 64 * (1 - k * .92))
    return pygame.transform.smoothscale(s, (max(1, int(w)), max(1, int(h))))


class TemaVigilia:
    def __init__(self):
        self.tam, self.anim, self.t0 = None, None, 0.0
        self.inicio, self.proxima, self.auto, self.nacido = -99.0, None, None, None
        self.animation_power = 0.0

    # ---------- preparación (solo al cambiar el tamaño) ----------
    def _preparar(self, W, H):
        self.tam = (W, H)
        self.R = min(W * .36, H * .56)
        self.ri = self.R * .40
        self.cx, self.cy = W / 2, H * .45
        fuente = lambda n: pygame.font.SysFont("consolas,couriernew,monospace", max(9, int(n)), bold=True)
        self.ui, self.chica, self.grande = fuente(13), fuente(self.R * .032), fuente(self.R * .07)
        self._textos = {}
        rng = random.Random(7)
        R2 = self.R
        # anillos hexadecimales: dos versiones de cada uno para que los números cambien
        self.anillos = [[self._anillo(k, cant, col, rng) for _ in range(2)]
                        for k, cant, col in ((.87, 46, (160, 255, 214)), (.68, 30, (226, 190, 255)))]
        self.fondo = degradado(W, H, FONDO, (38, 10, 70))
        self.esclera = degradado(R2 * 2.1, R2 * 1.3, (16, 2, 38, 255), (108, 72, 168, 255))
        self.disco = self._crear_iris(rng)
        self.halo = degradado(self.ri * 3, self.ri * 3, (0, 0, 0), (58, 18, 100))
        self.motas = [(rng.random(), rng.random(), rng.uniform(.01, .035), rng.uniform(1, 2.6), rng.random() * 6) for _ in range(55)]
        self.flujo = pygame.Surface((W, H), pygame.SRCALPHA)
        for x in range(8, W, 34):
            for y in range(0, H, 17):
                if rng.random() < .08:
                    self.flujo.blit(self._texto(rng.choice(HEX) + rng.choice(HEX), rng.choice((VERDE_OSC, VIOLETA_OSC))), (x, y))
        self.velo = pygame.Surface((W, H), pygame.SRCALPHA)
        self.velo.fill((255, 255, 255, 170))
        for i in range(12):                       # hueco suave alrededor del ojo
            k = 1.5 - i * .05
            caja = pygame.Rect(0, 0, self.R * 2 * k, self.R * 1.25 * k)
            caja.center = (self.cx, self.cy)
            pygame.draw.ellipse(self.velo, (255, 255, 255, max(0, 150 - i * 22)), caja)
        self.capa = pygame.Surface((W, H), pygame.SRCALPHA)
        self.mascara = pygame.Surface((W, H), pygame.SRCALPHA)
        self.iris = pygame.Surface((W, H), pygame.SRCALPHA)

    def _crear_iris(self, rng):
        """Iris a doble resolución (bordes finos al reducir): filamentos violeta, lila y menta."""
        r = self.ri * 2
        s = pygame.Surface((int(r * 2.1), int(r * 2.1)), pygame.SRCALPHA)
        c = r * 1.05
        polar = lambda a, d: (c + math.cos(a) * d * r, c + math.sin(a) * d * r)
        for i in range(30):
            k = i / 29
            pygame.draw.circle(s, tono((24, 2, 58), (126, 58, 214), k ** .7), (c, c), r * (1 - .62 * k))
        for desde, hasta, a_color, b_color, cuantos in (
                (.50, .97, (70, 24, 150), (190, 120, 255), 420),
                (.44, .78, (150, 80, 240), (244, 205, 255), 260),
                (.30, .58, (70, 230, 190), (205, 255, 232), 190)):
            for _ in range(cuantos):
                a = rng.random() * math.tau
                d0, d1 = desde + rng.random() * .1, hasta - rng.random() * .22
                medio = polar(a + rng.uniform(-.06, .06), (d0 + d1) / 2)
                pygame.draw.lines(s, tono(a_color, b_color, rng.random()), False, (polar(a, d0), medio, polar(a, d1)), 2)
        pygame.draw.circle(s, (14, 0, 36), (c, c), r, int(r * .07))
        pygame.draw.circle(s, (196, 140, 255), (c, c), r, 3)
        return pygame.transform.smoothscale(s, (s.get_width() // 2, s.get_height() // 2))

    def _anillo(self, k, cantidad, color, rng):
        r = self.ri * k
        lado = int(r * 2 + self.R * .08)
        s = pygame.Surface((lado, lado), pygame.SRCALPHA)
        for i in range(cantidad):
            a = i * math.tau / cantidad
            g = self.chica.render(rng.choice(HEX), True, BLANCO if rng.random() < .08 else color)
            g = pygame.transform.rotate(g, -math.degrees(a) - 90)
            s.blit(g, g.get_rect(center=(lado / 2 + math.cos(a) * r, lado / 2 + math.sin(a) * r)))
        return s

    def _texto(self, t, color, fuente=None):
        fuente = fuente or self.ui
        clave = (t, color, id(fuente))
        g = self._textos.get(clave)
        if g is None:
            if len(self._textos) > 300:
                self._textos.clear()
            g = self._textos[clave] = fuente.render(t, True, color)
        return g

    # ---------- animaciones ----------
    def despertar(self, ahora):
        """Protocolo Negro (conserva el nombre público que usa la app)."""
        if ahora - self.inicio > DURACION:
            self.inicio, self.anim = ahora, None

    def iniciar(self, nombre, ahora):
        if ahora - self.inicio > DURACION:
            self.anim, self.t0 = nombre, ahora

    def deep_scan(self, ahora):
        self.iniciar("scan", ahora)

    def breach(self, ahora):
        self.iniciar("breach", ahora)

    def system_awakening(self, ahora):
        self.iniciar("boot", ahora)

    def _fases(self, ahora):
        if self.nacido is None:
            self.nacido, self.proxima, self.auto = ahora, ahora + 30, ahora + 13
            self.system_awakening(ahora)
        if ahora >= self.proxima:
            self.despertar(ahora)
            self.proxima = ahora + random.uniform(30, 45)
        if self.anim and ahora - self.t0 > ANIMS[self.anim]:
            self.anim = None
        if ahora >= self.auto:
            self.iniciar(random.choice(("scan", "scan", "breach")), ahora)
            self.auto = ahora + random.uniform(12, 20)
        s = ahora - self.inicio
        s = s if 0 <= s <= DURACION else None
        p = (ahora - self.t0) / ANIMS[self.anim] if self.anim else 0.0
        return s, p

    # ---------- dibujo ----------
    def _parpado(self, signo, abre, escala=1.0):
        puntos = []
        for i in range(41):
            u = i / 20 - 1
            c = max(0.0, 1 - u * u)
            alto = -.52 * c ** .8 * (1 - .14 * u) if signo < 0 else .38 * c ** .95
            puntos.append((self.cx + u * self.R * escala, self.cy + (-.10 * u + alto * abre * escala) * self.R))
        return puntos

    def dibujar(self, pantalla, mx, my, abre, pupila, ahora, audio=0.0):
        if pantalla.get_size() != self.tam:
            self._preparar(*pantalla.get_size())
        W, H = self.tam
        R, ri, cx, cy = self.R, self.ri, self.cx, self.cy
        s, p = self._fases(ahora)
        poder = 0.0 if s is None else max(0.0, min(1.0, s / .8, (DURACION - s) / .8))
        self.animation_power = max(poder, max(0.0, min(1.0, p * 5, (1 - p) * 5)) if self.anim else 0.0)
        corte = math.sin(math.pi * p) if self.anim == "breach" else 0.0
        if s is not None and s < 1.5:
            corte = math.sin(math.pi * s / 1.5)
        arranque = p if self.anim == "boot" else 1.0
        fijado = s is not None and s > 4.5

        pantalla.blit(self.fondo, (0, 0))
        self.capa.fill((0, 0, 0, 0))
        y = int(ahora * 20) % H
        self.capa.blit(self.flujo, (0, y))
        self.capa.blit(self.flujo, (0, y - H))
        self.capa.blit(self.velo, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        pantalla.blit(self.capa, (0, 0))
        for x, yy, vel, tam, fase in self.motas:
            brillo = .35 + .65 * (.5 + .5 * math.sin(ahora * 1.3 + fase))
            pos = (x * W + math.sin(ahora * .4 + fase) * 14, (yy - ahora * vel) % 1 * H)
            pygame.draw.circle(pantalla, tono(FONDO, (190, 160, 255) if fase > 1.5 else VERDE, brillo), pos, tam)
        pantalla.blit(self.halo, self.halo.get_rect(center=(cx, cy)), special_flags=pygame.BLEND_RGB_ADD)

        arriba, abajo = self._parpado(-1, abre), self._parpado(1, abre)
        borde = arriba + abajo[::-1]

        # --- interior del ojo: todo va a una capa que recortan los párpados ---
        capa = self.iris
        capa.fill((0, 0, 0, 0))
        ix, iy = cx + mx * R * .22, cy + my * R * .09
        capa.blit(self.esclera, self.esclera.get_rect(center=(cx, cy)))
        disco = pygame.transform.rotozoom(self.disco, math.sin(ahora * .25) * 8 + corte * 40,
                                          1 + .008 * math.sin(ahora * 2) + corte * .15)
        capa.blit(disco, disco.get_rect(center=(ix, iy)))
        for n, versiones in enumerate(self.anillos):
            if arranque < .2 + n * .3:
                continue
            giro = ahora * (7, -11)[n] * (1 + 9 * poder * (not fijado))
            img = pygame.transform.rotozoom(versiones[int(ahora * 2 + n) % 2], giro % 360, 1 + corte * (.45, -.3)[n])
            capa.blit(img, img.get_rect(center=(ix, iy)))
        # pupila: diafragma hexagonal; al fijar el objetivo se vuelve rendija
        rp = ri * (.22 + .28 * min(1.0, pupila) + .03 * audio)
        ancho = rp * (.28 if fijado else 1.0)
        hexa = [(ix + math.cos(a) * ancho, iy + math.sin(a) * rp * (1.25 if fijado else 1))
                for a in (i * math.tau / 6 + ahora * .4 * (not fijado) - math.pi / 2 * fijado for i in range(6))]
        brillo_p = VERDE if fijado else (178, 140, 255)
        pygame.draw.ellipse(capa, brillo_p, (ix - ancho * 1.09, iy - rp * 1.09, ancho * 2.18, rp * 2.18), 3)
        pygame.draw.ellipse(capa, (5, 0, 14), (ix - ancho, iy - rp, ancho * 2, rp * 2))
        pygame.draw.aalines(capa, (70, 190, 150), True, [(ix + (x - ix) * .62, iy + (y - iy) * .62) for x, y in hexa])
        pygame.draw.circle(capa, VERDE if fijado else BLANCO, (ix, iy), max(2, ri * .03))
        # sombra bajo el párpado y reflejos de cristal
        sombra = [(x, y + R * .045) for x, y in arriba]
        pygame.draw.lines(capa, (14, 0, 32), False, sombra, max(2, int(R * .07)))
        for dx, dy, radio in ((-.34, -.34, .085), (.30, .28, .04)):
            q = (ix + dx * ri, iy + dy * ri)
            pygame.draw.circle(capa, (198, 170, 255), q, ri * radio * 1.35)
            pygame.draw.circle(capa, (255, 252, 255), q, ri * radio)
        barrido = p if self.anim == "scan" else ((s - 1.5) / 1.5) % 1 if s is not None and 1.5 < s < 4.5 else None
        if barrido is not None:
            yy = cy + (barrido - .5) * R
            for d, col in ((-8, VERDE_OSC), (-4, VERDE_OSC), (0, VERDE)):
                pygame.draw.line(capa, col, (cx - R, yy + d), (cx + R, yy + d), 2)
        self.mascara.fill((0, 0, 0, 0))
        pygame.draw.polygon(self.mascara, (255, 255, 255, 255), borde)
        capa.blit(self.mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        pantalla.blit(capa, (0, 0))

        # --- párpados en cintas de luz y pestañas curvas, por delante del iris ---
        for pts, signo, grosor in ((arriba, -1, .034), (abajo, 1, .016)):
            otro = [(x, y + signo * R * grosor * math.sin(math.pi * i / 40)) for i, (x, y) in enumerate(pts)]
            pygame.draw.polygon(pantalla, (170, 92, 255), pts + otro[::-1])
            pygame.draw.aalines(pantalla, (236, 208, 255), False, pts)
        for i in range(4, 39, 2):
            x, y = arriba[i]
            u = (i - 20) / 20
            largo = R * (.13 + .07 * u + .025 * (i % 4 == 0)) * (.35 + .65 * abre)
            p1 = (x + u * largo * .5, y - largo * .9)
            p2 = (x + u * largo * 1.5 + largo * .1, y - largo * .95 - math.sin(ahora * 1.4 + i) * 2)
            curva = [tuple((1 - k) ** 2 * a + 2 * k * (1 - k) * b + k * k * c for a, b, c in zip((x, y), p1, p2))
                     for k in (j / 10 for j in range(11))]
            ancha = [(a + R * .011 * (1 - j / 10), b) for j, (a, b) in enumerate(curva)]
            pygame.draw.polygon(pantalla, (146, 76, 232), curva + ancha[::-1])
            pygame.draw.aalines(pantalla, (206, 160, 255), False, curva)
            if i % 6 == 4:
                pygame.draw.circle(pantalla, VERDE, p2, 2)
        for i in range(4, 37, 4):                       # destellos bajo el ojo
            x, y = abajo[i]
            g = self._texto(HEX[(i + int(ahora * 2)) % 16], (112, 82, 176), self.chica)
            pantalla.blit(g, g.get_rect(center=(x, y + R * .08)))

        # resplandor: copia reducida y ampliada, sumada encima
        luz = pygame.transform.smoothscale(pantalla, (W // 7, H // 7))
        luz = pygame.transform.smoothscale(luz, (W, H))
        luz.fill((135, 125, 160), special_flags=pygame.BLEND_RGB_MULT)
        pantalla.blit(luz, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        self._hud(pantalla, ahora, s, p, mx, my, ix, iy)
        if corte > .05:
            rng = random.Random(int(ahora * 14))
            for _ in range(int(2 + corte * 6)):
                yy, h = rng.randrange(H - 10), rng.randint(2, 9)
                pantalla.blit(pantalla.subsurface((0, yy, W, h)).copy(), (rng.randint(-30, 30) * corte, yy))

    def _hud(self, pantalla, ahora, s, p, mx, my, ix, iy):
        # el tercio inferior queda libre para los mensajes de la app
        W, H = self.tam
        R = self.R
        estado = ("PROTOCOLO NEGRO" if s is not None else
                  {"scan": "DEEP SCAN", "breach": "BREACH", "boot": "SYSTEM AWAKENING"}.get(self.anim, "OBSERVANDO"))
        g = self._texto(f"{NOMBRE}  //  {estado}", BLANCO)
        pantalla.blit(g, g.get_rect(midtop=(W / 2, 44)))
        for n, t in enumerate(("NODO VGL-07", f"X {mx:+.2f}  Y {my:+.2f}", f"ACTIVO {int(ahora - self.nacido):05d}s")):
            pantalla.blit(self._texto(t, VERDE), (12, 44 + n * 16))
        for n, t in enumerate(("ENLACE ESTABLE", "LENTE 01 [ON]", "REGISTRO " + "|" * (2 + int(ahora * 3) % 7))):
            g = self._texto(t, VERDE_OSC)
            pantalla.blit(g, (W - g.get_width() - 12, 44 + n * 16))
        if s is None or s < 1.5:
            if s is not None:
                g = self._texto("// INTRUSIÓN //", VERDE, self.grande)
                pantalla.blit(g, g.get_rect(center=(self.cx, H * .74)))
            return
        # mira que se cierra sobre el iris
        k = min(1.0, (s - 1.5) / 3.0)
        d = R * (1.25 - .77 * k * k * (3 - 2 * k))
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = ix + sx * d, iy + sy * d * .8
                pygame.draw.lines(pantalla, VERDE, False, ((x - sx * R * .1, y), (x, y), (x, y - sy * R * .1)), 3)
        log = ("> acceso a lente ........ OK", "> patrón detectado", "> trazando coordenadas", "> registro coincide")
        for n, t in enumerate(log[:int((s - 1.5) * 1.4) + 1]):
            pantalla.blit(self._texto(t, VERDE), (12, 104 + n * 16))
        if s > 4.5:
            if int(s * 5) % 2 or s > 5.5:
                g = self._texto("OBJETIVO FIJADO", VERDE, self.grande)
                pantalla.blit(g, g.get_rect(center=(self.cx, H * .74)))
            for n, (fx, fy) in enumerate(((.03, .28), (.85, .28), (.03, .48), (.85, .48))):
                if s < 4.8 + n * .3:
                    continue
                caja = pygame.Rect(W * fx, H * fy, W * .12, H * .13)
                pantalla.fill(FONDO, caja)
                pygame.draw.rect(pantalla, VERDE_OSC, caja, 1)
                pygame.draw.ellipse(pantalla, VIOLETA, caja.inflate(-caja.w * .3, -caja.h * .5), 2)
                pygame.draw.circle(pantalla, VERDE, (caja.centerx + mx * 8, caja.centery + my * 5), caja.h * .12)
                pantalla.blit(self._texto(f"CAM {n + 1:02d}", VERDE), (caja.x + 4, caja.y + 2))


if __name__ == "__main__":
    pygame.init()
    pantalla = pygame.display.set_mode((1100, 700))
    tema, reloj = TemaVigilia(), pygame.time.Clock()
    parpadeo, corriendo = -9.0, True
    while corriendo:
        t = pygame.time.get_ticks() / 1000
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE):
                corriendo = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_SPACE:
                    parpadeo = t
                accion = {pygame.K_x: tema.despertar, pygame.K_1: tema.deep_scan,
                          pygame.K_2: tema.breach, pygame.K_3: tema.system_awakening}.get(ev.key)
                if accion:
                    accion(t)
        if t - parpadeo > 4:
            parpadeo = t
        f = (t - parpadeo) / .24
        abre = max(.03, abs(1 - 2 * f) ** 1.5) if 0 <= f <= 1 else 1.0
        W, H = pantalla.get_size()
        px, py = pygame.mouse.get_pos()
        mx, my = math.tanh((px - W / 2) / (W * .45)), math.tanh((py - H / 2) / (H * .45))
        tema.dibujar(pantalla, mx, my, abre, .2 + .38 * max(0, 1 - math.hypot(mx, my)), t)
        pygame.display.flip()
        reloj.tick(30)
    pygame.quit()