"""Tema ANGEL: ojo ASCII perlado, iris dorado y luz lavanda.
Comparte la técnica de sombreado por caracteres de VIGILIA, con identidad y animaciones propias.
"""
import math
import random

import numpy as np
import pygame

NOMBRE = "ANGEL"
CHARS = " .:-=+*coaxzs#%&@"


def suave(a, b, x):
    k = np.clip((x - a) / (b - a), 0.0, 1.0)
    return k * k * (3.0 - 2.0 * k)


def mezcla(img, color, k):
    k = np.asarray(k, dtype=np.float32)[..., None]
    return img * (1.0 - k) + np.asarray(color, dtype=np.float32) * k


class TemaAngel:
    def __init__(self):
        self.tam = None
        self.glifos = {}
        self.inicio = -99.0
        self.proxima = None
        rng = np.random.default_rng(29)
        self.fibras = rng.random(256).astype(np.float32)
        self.fibras2 = rng.random(113).astype(np.float32)
        self.particulas = []
        self.ultimo_spawn = 0.0

    def despertar(self, ahora):
        """Activa la animación especial: el iris emite un resplandor dorado."""
        self.inicio = ahora

    def _fase(self, ahora):
        if self.proxima is None:
            self.proxima = ahora + random.uniform(17.0, 27.0)
        if ahora >= self.proxima:
            self.despertar(ahora)
            self.proxima = ahora + random.uniform(31.0, 47.0)
        s = ahora - self.inicio
        if not 0.0 <= s <= 6.5:
            return 0.0
        return float(max(0.0, min(1.0, s / 1.0, (6.5 - s) / 1.25)))

    def _preparar(self, W, H):
        self.tam = (W, H)
        self.cw, self.ch = (7, 9) if W >= 700 else (4, 6)
        self.cols, self.filas = W // self.cw + 1, H // self.ch + 1
        self.r = min(W * .34, H * .52)
        px = np.arange(self.cols, dtype=np.float32) * self.cw + self.cw / 2
        py = np.arange(self.filas, dtype=np.float32) * self.ch + self.ch / 2
        self.X, self.Y = np.meshgrid((px - W / 2) / self.r, (py - H / 2) / self.r)
        rng = np.random.default_rng(41)
        self.grano = rng.random(self.X.shape).astype(np.float32)
        self.fuente = pygame.font.SysFont("consolas,couriernew,monospace", self.ch + 2, bold=True)
        self.ui = pygame.font.SysFont("consolas,monospace", 13, bold=True)
        self.glifos = {}
        self.pestanas = [
            (random.Random(i + 91).random(), random.Random(i + 391).random())
            for i in range(70)
        ]

    def dibujar(self, pantalla, mx, my, abre, pupila, ahora, audio=0.0):
        if pantalla.get_size() != self.tam:
            self._preparar(*pantalla.get_size())
        W, H = self.tam
        X, Y = self.X, self.Y
        poder = self._fase(ahora)

        # Ojo almendrado y asimétrico, con el mismo volumen ASCII de VIGILIA.
        u = np.clip(X / 1.30, -1.0, 1.0)
        eje = -.10 * u + .025
        curva = np.clip(1.0 - u * u, 0.0, 1.0)
        arriba = eje - .66 * curva ** .80 * (1.0 - .14 * u) * abre
        abajo = eje + .47 * curva ** .95 * (1.0 + .10 * u) * abre
        dentro = suave(0.0, .03, Y - arriba) * suave(0.0, .03, abajo - Y) * (np.abs(X) < 1.30)

        # Fondo de piel lavanda-gris, con luz cálida alrededor de la cuenca.
        d = np.sqrt((X / 1.78) ** 2 + ((Y + .02) / 1.12) ** 2)
        luz = np.clip(1.0 - d, 0.0, 1.0) ** .8
        img = np.stack((
            47 + 87 * luz,
            39 + 68 * luz,
            66 + 91 * luz,
        ), axis=-1).astype(np.float32)
        img *= (.90 + .20 * self.grano)[..., None]

        # Sombras de cuenca y pliegues en tonos malva y ciruela.
        pliegue = eje - .90 * curva ** .65
        img = mezcla(img, (24, 18, 35), np.exp(-((Y - pliegue) / .055) ** 2) * curva ** .3 * .82)
        img = mezcla(img, (151, 112, 157), np.exp(-((Y - pliegue - .095) / .075) ** 2) * curva * .48)
        ojeras = eje + .68 * curva ** .6
        img = mezcla(img, (35, 25, 45), np.exp(-((Y - ojeras) / .10) ** 2) * curva * .58)
        img = mezcla(img, (194, 157, 170), np.exp(-((Y - abajo - .035) / .026) ** 2) * (np.abs(X) < 1.32) * .68)
        img = mezcla(img, (34, 23, 43), np.exp(-((Y - arriba + .045) / .042) ** 2) * (np.abs(X) < 1.32) * .92)

        # Esclerótica marfil: no blanco puro; tiene gradiente y sombra de párpado.
        esfera = np.clip(1.0 - (X / 1.38) ** 2 - (Y / .92) ** 2, 0.0, 1.0)
        perla = (.28 + .72 * esfera ** .62)[..., None] * np.array((235, 220, 205), np.float32)
        perla *= (.94 + .12 * self.grano)[..., None]
        perla = mezcla(perla, (190, 164, 178), np.clip((np.abs(X) - .72) * .34, 0, .25))
        venas_luz = np.exp(-((Y - .16 * np.sin(X * 5)) / .012) ** 2) * (np.abs(X) > .72) * .10
        perla = mezcla(perla, (190, 135, 145), venas_luz)

        # Iris ámbar/dorado con fibras radiales y anillo limbar oscuro.
        ix, iy = mx * .34, my * .15
        dx, dy = X - ix, Y - iy
        dist = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx) / (2.0 * math.pi) + .5
        ri = .46
        rn = dist / ri
        giro = poder * .035 * np.sin(rn * 8.0 - ahora * 3.0)
        a = (ang + giro) % 1.0
        f1 = self.fibras[(a * 255).astype(int)]
        f2 = self.fibras2[((a + rn * .07) % 1.0 * 112).astype(int)]
        fibra = .58 * f1 + .42 * f2
        iris = np.stack((
            151 + 91 * fibra,
            91 + 91 * fibra ** 1.7,
            35 + 54 * fibra,
        ), axis=-1).astype(np.float32)
        iris *= (.76 + .30 * np.clip(dy / ri + .5, 0, 1))[..., None]
        collar = np.exp(-((rn - .53 - .045 * f2) / .065) ** 2)
        iris = mezcla(iris, (255, 220, 151), collar * (.48 + .42 * audio + .42 * poder))
        iris = mezcla(iris, (53, 34, 28), suave(.82, 1.0, rn))

        # Pupila redonda, con dilatación sutil y reflejos de luz.
        rp = ri * min(.76, .19 + .60 * pupila)
        rp *= 1.0 + .025 * math.sin(ahora * 2.1)
        forma_p = np.sqrt((dx / rp) ** 2 + (dy / rp) ** 2)
        iris = mezcla(iris, (255, 232, 183), np.exp(-((forma_p - 1.18) / .18) ** 2) * poder * .85)
        iris = mezcla(iris, (16, 13, 18), 1.0 - suave(.91, 1.08, forma_p))

        globo = mezcla(perla, iris, 1.0 - suave(.95, 1.06, rn))
        # Sombra superior: el ojo queda encajado bajo el párpado.
        globo *= (.18 + .82 * suave(-.02, .38, Y - arriba))[..., None]
        for gx, gy, rx, ry, k in ((-.15, -.14, .085, .070, 1.0), (.14, .14, .045, .035, .72)):
            g = np.sqrt(((dx - gx) / rx) ** 2 + ((dy - gy) / ry) ** 2)
            globo = mezcla(globo, (255, 249, 231), (1.0 - suave(.68, 1.18, g)) * k)
        lag = np.sqrt(((X + 1.12) / .14) ** 2 + ((Y - .13 * abre ** .5) / .08) ** 2)
        globo = mezcla(globo, (188, 112, 135), 1.0 - suave(.7, 1.1, lag))
        img = mezcla(img, (13, 10, 19), dentro) + globo * dentro[..., None]

        # El evento DESPERTAR ilumina el iris y baja un poco la luz del entorno.
        if poder > 0:
            img *= (1.0 - .22 * poder * (1.0 - dentro))[..., None]

        self._pintar_ascii(pantalla, np.clip(img, 0, 255))
        self._pintar_pestanas(pantalla, abre)

        # Halo dorado fino y luz que recorre el borde del iris durante el despertar.
        if poder > 0:
            radio = self.r * (.48 + .035 * math.sin(ahora * 2.4))
            pygame.draw.circle(
                pantalla, (232, 190, 112),
                (int(W / 2 + ix * self.r), int(H / 2 + iy * self.r)),
                max(2, int(radio)), 1
            )
        self._actualizar_particulas(pantalla, ahora)
        if audio > .025:
            alpha_width = max(1, min(3, int(audio * 8)))
            pygame.draw.ellipse(
                pantalla, (195, 157, 105),
                (int(W*.13), int(H*.18), int(W*.74), int(H*.64)),
                alpha_width
            )

        estado = "DESPERTANDO" if poder > .08 else "OBSERVANDO"
        color_ui = (235, 198, 139) if poder > .08 else (207, 177, 215)
        etiqueta = self.ui.render(f"{NOMBRE}  //  {estado}", True, color_ui)
        pantalla.blit(etiqueta, (14, H - 24))

    def _pintar_ascii(self, pantalla, img):
        W, H = self.tam
        base = pygame.surfarray.make_surface((img * .38).astype(np.uint8).swapaxes(0, 1))
        pantalla.blit(pygame.transform.scale(base, (self.cols * self.cw, self.filas * self.ch)), (0, 0))
        brillo = img.max(axis=-1) / 255.0
        idx = (brillo ** .85 * (len(CHARS) - 1)).astype(int)
        q = (np.clip(img * 1.12, 0, 255) / 36).astype(int)
        clave = idx * 512 + q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]
        js, iss = np.nonzero(idx)
        lote = []
        for j, i, k in zip(js.tolist(), iss.tolist(), clave[js, iss].tolist()):
            glifo = self.glifos.get(k)
            if glifo is None:
                n, c = divmod(k, 512)
                color = (c // 64 * 36, c // 8 % 8 * 36, c % 8 * 36)
                glifo = self.glifos[k] = self.fuente.render(CHARS[n], True, color)
            lote.append((glifo, (i * self.cw, j * self.ch)))
        pantalla.blits(lote, False)

    def _punto(self, x, y):
        return (self.tam[0] / 2 + x * self.r, self.tam[1] / 2 + y * self.r)

    def _pintar_pestanas(self, pantalla, abre):
        for n, (a, b) in enumerate(self.pestanas):
            superior = n < 46
            u = -.94 + 1.90 * ((n / 45) if superior else ((n - 46) / 23))
            curva = max(0.0, 1.0 - u * u)
            eje = -.10 * u + .025
            if superior:
                y = eje - .66 * curva ** .80 * (1.0 - .14 * u) * abre
                largo = .15 + .18 * a + .08 * max(0.0, u)
                sy = -1 + 1.6 * (1.0 - abre)
            else:
                y = eje + .47 * curva ** .95 * (1.0 + .10 * u) * abre
                largo = .05 + .09 * a
                sy = 1
            x = u * 1.30
            lado = u * .85 + (b - .5) * .22
            p0 = (x, y)
            p1 = (x + lado * largo * .35, y + sy * largo * .85)
            p2 = (x + lado * largo * 1.30, y + sy * largo * .65)
            izq, der = [], []
            grosor = .022 if superior else .010
            for i in range(9):
                k = i / 8
                px = (1-k)**2*p0[0] + 2*k*(1-k)*p1[0] + k*k*p2[0]
                py = (1-k)**2*p0[1] + 2*k*(1-k)*p1[1] + k*k*p2[1]
                g = grosor * (1-k)
                izq.append(self._punto(px-g, py))
                der.append(self._punto(px+g, py))
            pygame.draw.polygon(pantalla, (35, 24, 39), izq + der[::-1])
            pygame.draw.aalines(pantalla, (157, 119, 157), False, izq)

    def _actualizar_particulas(self, pantalla, ahora):
        if ahora - self.ultimo_spawn >= .24 and len(self.particulas) < 10:
            self.ultimo_spawn = ahora
            self.particulas.append([
                random.uniform(0, self.tam[0]),
                self.tam[1] + random.uniform(0, 18),
                random.uniform(.25, .62),
                random.uniform(0, math.tau),
            ])
        vivas = []
        for p in self.particulas:
            p[1] -= p[2]
            p[3] += .025
            x = int(p[0] + math.sin(p[3]) * 2.0)
            y = int(p[1])
            if y > -5:
                vivas.append(p)
                brillo = .5 + .5 * math.sin(ahora * 2.2 + p[3])
                if brillo > .72:
                    pygame.draw.circle(pantalla, (226, 195, 151), (x, y), 2)
                else:
                    pygame.draw.circle(pantalla, (160, 132, 169), (x, y), 1)
        self.particulas = vivas
