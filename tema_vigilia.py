"""Tema VIGILIA: ojo realista en ASCII morado. El ojo que nunca duerme.

Prueba suelta:  python tema_vigilia.py   (ESPACIO parpadear, X animación, ESC salir)
"""
import math
import random

import numpy as np
import pygame

NOMBRE = "VIGILIA"
CHARS = " .:-=+*coaxzs#%&@"
DURACION = 7.0                      # segundos que dura "El Despertar"


def suave(a, b, x):
    k = np.clip((x - a) / (b - a), 0.0, 1.0)
    return k * k * (3 - 2 * k)


def mezcla(img, color, k):
    k = np.asarray(k, dtype=np.float32)[..., None]
    return img * (1 - k) + np.asarray(color, dtype=np.float32) * k


class TemaVigilia:
    def __init__(self):
        self.tam = None
        self.glifos = {}
        self.inicio = -99.0
        self.proxima = None
        rng = np.random.default_rng(7)
        self.fibras = rng.random(256).astype(np.float32)
        self.fibras2 = rng.random(97).astype(np.float32)

    # ---------- preparación (solo al cambiar el tamaño de la ventana) ----------
    def _preparar(self, W, H):
        self.tam = (W, H)
        self.cw, self.ch = (7, 9) if W >= 700 else (4, 6)
        self.cols, self.filas = W // self.cw + 1, H // self.ch + 1
        self.r = min(W * .34, H * .52)
        px = np.arange(self.cols, dtype=np.float32) * self.cw + self.cw / 2
        py = np.arange(self.filas, dtype=np.float32) * self.ch + self.ch / 2
        self.X, self.Y = np.meshgrid((px - W / 2) / self.r, (py - H / 2) / self.r)
        rng = np.random.default_rng(13)
        self.grano = rng.random(self.X.shape).astype(np.float32)
        self.fuente = pygame.font.SysFont("consolas,couriernew,monospace", self.ch + 2, bold=True)
        self.ui = pygame.font.SysFont("consolas,monospace", 13, bold=True)
        self.glifos = {}
        self.venas = self._crear_venas()
        self.pestanas = [(random.Random(i).random(), random.Random(i + 500).random()) for i in range(70)]

    def _crear_venas(self):
        """Venas ramificadas que nacen en las esquinas y avanzan hacia el iris."""
        rng = random.Random(21)
        mapa = np.zeros(self.X.shape, dtype=np.float32) + 9.0   # 9 = sin vena

        def rama(x, y, ang, largo, avance):
            for _ in range(largo):
                ang += rng.uniform(-.5, .5)
                x += math.cos(ang) * .025
                y += math.sin(ang) * .025
                avance += .025
                i = int((x * self.r + self.tam[0] / 2) / self.cw)
                j = int((y * self.r + self.tam[1] / 2) / self.ch)
                if 0 <= i < self.cols and 0 <= j < self.filas:
                    mapa[j, i] = min(mapa[j, i], avance)
                if rng.random() < .07 and largo > 8:
                    rama(x, y, ang + rng.choice((-.9, .9)), largo // 3, avance)

        for lado in (-1, 1):
            for n in range(7):
                y = (n - 3) * .09
                rama(lado * 1.3, y, math.pi if lado > 0 else 0.0, rng.randint(22, 38), 0.0)
        return mapa

    # ---------- animación exclusiva ----------
    def despertar(self, ahora):
        if ahora - self.inicio > DURACION:
            self.inicio = ahora

    def _fase(self, ahora):
        if self.proxima is None:
            self.proxima = ahora + 12
        if ahora >= self.proxima:
            self.despertar(ahora)
            self.proxima = ahora + random.uniform(25, 40)
        s = ahora - self.inicio
        return s if 0 <= s <= DURACION else None

    # ---------- dibujo ----------
    def dibujar(self, pantalla, mx, my, abre, pupila, ahora, audio=0.0):
        if pantalla.get_size() != self.tam:
            self._preparar(*pantalla.get_size())
        W, H = self.tam
        X, Y = self.X, self.Y
        s = self._fase(ahora)
        poder = 0.0 if s is None else float(min(1.0, s / 1.2, (DURACION - s) / 1.0))
        self.animation_power = poder

        # Forma del ojo: almendra afilada, asimétrica y con la punta exterior elevada
        u = np.clip(X / 1.30, -1, 1)
        eje = -.10 * u + .03
        curva = np.clip(1 - u * u, 0, 1)
        arriba = eje - .66 * curva ** .80 * (1 - .14 * u) * abre
        abajo = eje + .47 * curva ** .95 * (1 + .10 * u) * abre
        dentro = suave(0, .03, Y - arriba) * suave(0, .03, abajo - Y) * (np.abs(X) < 1.30)

        # --- piel alrededor ---
        d = np.sqrt((X / 1.75) ** 2 + (Y / 1.08) ** 2)
        luz = np.clip(1 - d, 0, 1) ** .75
        img = np.stack((118 * luz, 26 * luz, 172 * luz), axis=-1).astype(np.float32)
        img *= (.82 + .36 * self.grano)[..., None]
        # pliegue del párpado, cuenca hundida y bordes húmedos
        pliegue = eje - .90 * curva ** .65
        img = mezcla(img, (8, 0, 18), np.exp(-((Y - pliegue) / .05) ** 2) * curva ** .3 * .9)
        img = mezcla(img, (150, 65, 190), np.exp(-((Y - pliegue - .09) / .07) ** 2) * curva * .45)
        ojeras = eje + .68 * curva ** .6
        img = mezcla(img, (18, 0, 35), np.exp(-((Y - ojeras) / .09) ** 2) * curva * .7)
        en_ancho = (np.abs(X) < 1.32)
        img = mezcla(img, (185, 80, 205), np.exp(-((Y - abajo - .035) / .025) ** 2) * en_ancho * .8)
        img = mezcla(img, (10, 0, 20), np.exp(-((Y - arriba + .045) / .040) ** 2) * en_ancho * .95)

        # --- globo ocular ---
        esfera = np.clip(1 - (X / 1.38) ** 2 - (Y / .92) ** 2, 0, 1)
        blanco = (.22 + .78 * esfera ** .65)[..., None] * np.array((196, 132, 238), np.float32)
        blanco *= (.90 + .20 * self.grano)[..., None]
        venas = (self.venas < .55 + .95 * poder)
        blanco = mezcla(blanco, (112, 8, 118), venas * (.65 + .30 * poder))

        # --- iris ---
        ix, iy = mx * .34, my * .15
        dx, dy = X - ix, Y - iy
        dist = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx) / (2 * math.pi) + .5
        ri = .46
        rn = dist / ri
        giro = poder * .10 * np.sin(rn * 7 - ahora * 4)
        a = (ang + giro) % 1.0
        f1 = self.fibras[(a * 255).astype(int)]
        f2 = self.fibras2[((a + rn * .05) % 1.0 * 96).astype(int)]
        fibra = .55 * f1 + .45 * f2
        iris = np.stack((95 + 120 * fibra, 8 + 75 * fibra ** 2, 165 + 90 * fibra), axis=-1).astype(np.float32)
        iris *= (.70 + .45 * np.clip(dy / ri + .5, 0, 1))[..., None]      # reflejo abajo
        collar = np.exp(-((rn - .52 - .05 * f2) / .07) ** 2)
        iris = mezcla(iris, (245, 150, 255), collar * (.55 + .40 * audio))
        iris = mezcla(iris, (22, 0, 45), suave(.78, 1.0, rn))              # anillo limbar

        # --- pupila: se dilata, y durante el despertar se vuelve una rendija ---
        rp = ri * min(.78, .18 + .62 * pupila)
        rp *= 1 + .025 * math.sin(ahora * 2.3)                             # respira
        ancho = rp * (1 - .78 * poder)
        alto = rp * (1 + .75 * poder)
        forma_p = np.sqrt((dx / ancho) ** 2 + (dy / alto) ** 2)
        if poder > 0:
            iris = mezcla(iris, (255, 190, 255), np.exp(-((forma_p - 1.25) / .22) ** 2) * poder)
        iris = mezcla(iris, (2, 0, 6), 1 - suave(.92, 1.10, forma_p))

        globo = mezcla(blanco, iris, 1 - suave(.95, 1.06, rn))
        # sombra que proyecta el párpado superior
        globo *= (.22 + .78 * suave(0, .34, Y - arriba))[..., None]
        # reflejos de luz (lo que hace que parezca vivo)
        for gx, gy, rx, ry, k in ((-.15, -.13, .085, .070, 1.0), (.14, .14, .045, .035, .75)):
            g = np.sqrt(((dx - gx) / rx) ** 2 + ((dy - gy) / ry) ** 2)
            globo = mezcla(globo, (255, 245, 255), (1 - suave(.7, 1.2, g)) * k)
        # carúncula (lagrimal)
        lag = np.sqrt(((X + 1.12) / .14) ** 2 + ((Y - .13 * abre ** .5) / .08) ** 2)
        globo = mezcla(globo, (172, 45, 150), 1 - suave(.7, 1.1, lag))
        img = mezcla(img, (0, 0, 0), dentro) + globo * dentro[..., None]

        # el fondo se apaga mientras despierta
        if poder > 0:
            img *= (1 - .55 * poder * (1 - dentro))[..., None]

        self._pintar_ascii(pantalla, np.clip(img, 0, 255))
        self._pintar_digitos(pantalla, ahora, ix, iy, poder)
        self._pintar_pestanas(pantalla, abre)
        if poder > 0:
            self._pintar_ojos_ocultos(pantalla, s, ix, iy)
        estado = "DESPERTANDO" if poder > 0 else "OBSERVANDO"
        etiqueta = self.ui.render(f"{NOMBRE}  //  {estado}", True, (205, 135, 255))
        pantalla.blit(etiqueta, (14, H - 24))

    def _pintar_ascii(self, pantalla, img):
        W, H = self.tam
        # fondo tenue bajo las letras para que el volumen se lea
        base = pygame.surfarray.make_surface((img * .38).astype(np.uint8).swapaxes(0, 1))
        pantalla.blit(pygame.transform.scale(base, (self.cols * self.cw, self.filas * self.ch)), (0, 0))

        brillo = img.max(axis=-1) / 255.0
        idx = (brillo ** .85 * (len(CHARS) - 1)).astype(int)
        q = (np.clip(img * 1.15, 0, 255) / 36).astype(int)          # 8 niveles por canal
        clave = idx * 512 + q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]
        js, iss = np.nonzero(idx)
        lote = []
        for j, i, k in zip(js.tolist(), iss.tolist(), clave[js, iss].tolist()):
            g = self.glifos.get(k)
            if g is None:
                n, c = divmod(k, 512)
                color = (c // 64 * 36, c // 8 % 8 * 36, c % 8 * 36)
                g = self.glifos[k] = self.fuente.render(CHARS[n], True, color)
            lote.append((g, (i * self.cw, j * self.ch)))
        pantalla.blits(lote, False)

    def _punto(self, x, y):
        return (self.tam[0] / 2 + x * self.r, self.tam[1] / 2 + y * self.r)

    def _pintar_digitos(self, pantalla, ahora, ix, iy, poder):
        """Capa numérica visible: los dígitos forman anillos y pequeñas corrientes."""
        W, H = self.tam
        if not hasattr(self, "_fuente_digitos"):
            self._fuente_digitos = pygame.font.SysFont("consolas", max(10, self.ch + 5), bold=True)
            self._cache_digitos = {}
        # Centro del iris en coordenadas de pantalla.
        cx, cy = self._punto(ix, iy)
        radio = self.r * .46
        paso = max(12, self.cw * 2)
        columnas = int((radio * 2) // paso)
        filas = int((radio * 2) // paso)
        for gy in range(filas + 1):
            for gx in range(columnas + 1):
                px = cx - radio + gx * paso
                py = cy - radio + gy * paso
                dx, dy = (px - cx) / max(1, radio), (py - cy) / max(1, radio)
                distancia = math.hypot(dx, dy)
                if distancia > 1.0 or distancia < .24:
                    continue
                # Patrón pseudoaleatorio estable que cambia lentamente con el tiempo.
                columna = gx + gy * 17
                pulso = (math.sin(ahora * 2.1 + columna * .73) + 1) * .5
                valor = (columna * 7 + int(ahora * 2 + gy * 3)) % 16
                caracter = "0123456789ABCDEF"[valor]
                color = (int(125 + 105 * pulso), int(55 + 90 * pulso), 255)
                clave = (caracter, color)
                glyph = self._cache_digitos.get(clave)
                if glyph is None:
                    glyph = self._fuente_digitos.render(caracter, True, color)
                    self._cache_digitos[clave] = glyph
                # Los dígitos resaltan más durante el despertar, sin tapar la pupila.
                glyph.set_alpha(int(105 + 125 * pulso + 20 * poder))
                pantalla.blit(glyph, (int(px - glyph.get_width()/2), int(py - glyph.get_height()/2)))

        # Corrientes hexadecimales discretas en los laterales del ojo.
        fuente = pygame.font.SysFont("consolas", max(9, self.ch + 1), bold=True)
        for lado in (-1, 1):
            for n in range(8):
                x = W / 2 + lado * self.r * (1.08 + .12 * (n % 3))
                y = H / 2 - self.r * .68 + n * self.r * .19
                avance = (n * 5 + int(ahora * (3 + poder * 5))) % 16
                texto = f"{avance:X}{(avance * 7 + n) % 16:X}"
                brillo = int(75 + 125 * ((math.sin(ahora * 1.7 + n) + 1) * .5))
                glyph = fuente.render(texto, True, (brillo, 65, 255))
                glyph.set_alpha(115 + int(100 * poder))
                pantalla.blit(glyph, (int(x), int(y)))

    def _pintar_pestanas(self, pantalla, abre):
        for n, (a, b) in enumerate(self.pestanas):
            sup = n < 46
            u = -.94 + 1.90 * ((n / 45) if sup else ((n - 46) / 23))
            curva = max(0.0, 1 - u * u)
            eje = -.10 * u + .03
            if sup:
                y = eje - .66 * curva ** .80 * (1 - .14 * u) * abre
                largo = .15 + .18 * a + .08 * max(0, u)
                sy = -1 + 1.6 * (1 - abre)          # al cerrar, caen hacia abajo
            else:
                y = eje + .47 * curva ** .95 * (1 + .10 * u) * abre
                largo = .05 + .09 * a
                sy = 1
            x = u * 1.30
            lado = u * .85 + (b - .5) * .22
            # curva: sale hacia un lado y la punta se riza hacia arriba
            p0 = (x, y)
            p1 = (x + lado * largo * .35, y + sy * largo * .85)
            p2 = (x + lado * largo * 1.30, y + sy * largo * .65)
            izq, der = [], []
            grosor = .022 if sup else .010
            for i in range(9):
                k = i / 8
                cx = (1 - k) ** 2 * p0[0] + 2 * k * (1 - k) * p1[0] + k * k * p2[0]
                cy = (1 - k) ** 2 * p0[1] + 2 * k * (1 - k) * p1[1] + k * k * p2[1]
                g = grosor * (1 - k)
                izq.append(self._punto(cx - g, cy))
                der.append(self._punto(cx + g, cy))
            pygame.draw.polygon(pantalla, (8, 0, 14), izq + der[::-1])
            pygame.draw.aalines(pantalla, (105, 40, 150), False, izq)

    def _pintar_ojos_ocultos(self, pantalla, s, ix, iy):
        """Pequeños ojos se abren en la oscuridad, uno por uno, y todos miran al centro."""
        W, H = self.tam
        sitios = ((.10, .17), (.89, .14), (.07, .72), (.93, .68), (.26, .90), (.76, .89), (.50, .07), (.17, .44))
        capa = pygame.Surface((W, H), pygame.SRCALPHA)
        for n, (fx, fy) in enumerate(sitios):
            t = s - 1.0 - n * .42
            if t < 0:
                continue
            a = min(1.0, t * 3, max(0.0, (DURACION - .4 - s) * 2.5))
            if .0 < (s * 1.3 + n * .7) % 2.9 < .14:        # cada uno parpadea a su ritmo
                a *= .1
            if a <= .02:
                continue
            x, y = fx * W, fy * H
            w = self.r * (.11 + .03 * (n % 3))
            h = w * .48 * a
            borde = [(x + w * k, y - h * (1 - k * k)) for k in (i / 8 - 1 for i in range(17))]
            borde += [(x - w * k, y + h * (1 - k * k)) for k in (i / 8 - 1 for i in range(17))]
            pygame.draw.polygon(capa, (175, 90, 225, int(200 * a)), borde)
            dx, dy = W / 2 - x, H / 2 - y
            d = math.hypot(dx, dy) or 1
            p = (x + dx / d * w * .25, y + dy / d * h * .25)
            pygame.draw.circle(capa, (60, 0, 105, 255), p, max(1, h * .80))
            pygame.draw.ellipse(capa, (0, 0, 0, 255), (p[0] - w * .05, p[1] - h * .75, max(2, w * .1), max(2, h * 1.5)))
            pygame.draw.lines(capa, (225, 160, 255, int(255 * a)), True, borde, 1)
        pantalla.blit(capa, (0, 0))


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
            elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_SPACE:
                parpadeo = t
            elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_x:
                tema.despertar(t)
        if t - parpadeo > 4:
            parpadeo = t
        f = (t - parpadeo) / .24
        abre = max(.03, abs(1 - 2 * f) ** 1.5) if 0 <= f <= 1 else 1.0
        W, H = pantalla.get_size()
        px, py = pygame.mouse.get_pos()
        mx, my = math.tanh((px - W / 2) / (W * .45)), math.tanh((py - H / 2) / (H * .45))
        pupila = .2 + .38 * max(0, 1 - math.hypot(mx, my))
        tema.dibujar(pantalla, mx, my, abre, pupila, t)
        pygame.display.flip()
        reloj.tick(30)
    pygame.quit()
