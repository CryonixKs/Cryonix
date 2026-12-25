"""
Tema ANGEL: ojo celestial con iris de vitral claro, pestañas doradas,
halos de geometría sagrada y parpadeo real.
"""
import math
import random
import numpy as np
import pygame

NOMBRE = "ANGEL"
SS = 2  # supermuestreo para suavizar bordes


def _bez(p0, p1, p2, t):
    s = 1.0 - t
    return (s*s*p0[0] + 2*s*t*p1[0] + t*t*p2[0], s*s*p0[1] + 2*s*t*p1[1] + t*t*p2[1])


def _pelo(surf, color, p0, p1, p2, grosor, n=14):
    """Pestaña curva que se afina hacia la punta."""
    a, b = [], []
    for i in range(n + 1):
        t = i / n
        x, y = _bez(p0, p1, p2, t)
        x2, y2 = _bez(p0, p1, p2, min(1.0, t + 0.01))
        x1, y1 = _bez(p0, p1, p2, max(0.0, t - 0.01))
        d = math.hypot(x2 - x1, y2 - y1) or 1.0
        nx, ny = -(y2 - y1) / d, (x2 - x1) / d
        g = grosor * (1.0 - t) * 0.5 + 0.35
        a.append((x + nx*g, y + ny*g))
        b.append((x - nx*g, y - ny*g))
    pygame.draw.polygon(surf, color, a + b[::-1])


def _rgba(r, g, b, a):
    arr = np.clip(np.dstack([r, g, b, a]), 0, 255).astype(np.uint8)
    h, w = arr.shape[:2]
    return pygame.image.frombuffer(arr.tobytes(), (w, h), "RGBA").convert_alpha()


def _resplandor(radio, color, fuerza):
    y, x = np.mgrid[-radio:radio, -radio:radio].astype(np.float32)
    f = np.clip(1.0 - np.sqrt(x*x + y*y) / radio, 0, 1) ** 2
    uno = np.ones_like(f)
    return _rgba(uno*color[0], uno*color[1], uno*color[2], f*fuerza)


class TemaAngel:
    def __init__(self, escala_iris=0.84):
        self.tam = None
        self.inicio = -99.0
        self.proxima = None
        self.escala_iris = float(escala_iris)
        self.particulas = []
        self.ultimo_spawn = 0.0
        self.ui = None

    def despertar(self, ahora):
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

    # ---------- geometría ----------
    def _curva(self, u, abre, superior):
        """Borde del párpado; u va de -1 (lagrimal) a 1 (extremo)."""
        a = self.a
        base = self.cy + a * (0.035 - 0.075 * u)
        arco = max(0.0, 1.0 - u*u)
        abajo = base + a * 0.37 * arco ** 0.92
        if superior:
            arriba = base - a * 0.50 * arco ** 0.82
            return abajo + (arriba - abajo) * abre
        return abajo

    def _borde(self, abre, superior, dy=0.0, k=SS, n=70):
        pts = []
        for i in range(n + 1):
            u = -1.0 + 2.0 * i / n
            arco = max(0.0, 1.0 - u*u)
            pts.append(((self.cx + u*self.a) * k, (self._curva(u, abre, superior) + dy*arco) * k))
        return pts

    # ---------- recursos ----------
    def _preparar(self, W, H):
        self.tam = (W, H)
        self.cx, self.cy = W * 0.5, H * 0.49
        self.a = a = min(W * 0.31, H * 0.51)
        self.ui = pygame.font.SysFont("consolas,monospace", 13, bold=True)
        self._cache_lids = {}
        self._cache_iris = {}
        self._cache_sombra = {}

        # Fondo cálido con rayos de luz
        y, x = np.mgrid[0:H//2, 0:W//2].astype(np.float32)
        dx, dy = (x*2 - self.cx) / a, (y*2 - self.cy) / a
        d = np.sqrt(dx*dx + dy*dy)
        ang = np.arctan2(dy, dx)
        rayos = (np.abs(np.cos(ang*8)) ** 40 + 0.6*np.abs(np.cos(ang*13 + 0.7)) ** 90) * np.exp(-d*0.75)
        luz = np.exp(-(d / 1.15) ** 2)
        fondo = _rgba(34 + 165*luz + 95*rayos, 26 + 135*luz + 78*rayos,
                      16 + 82*luz + 46*rayos, np.full_like(d, 255))
        self._fondo = pygame.transform.smoothscale(fondo, (W, H))

        self._adornar()

        # Aros fijos (un círculo no cambia al girar)
        aros = pygame.Surface((W*SS, H*SS), pygame.SRCALPHA)
        for rr, al, g in ((1.42, 90, 2), (1.36, 170, 3), (1.14, 150, 2), (1.10, 80, 1), (0.82, 70, 1)):
            pygame.draw.circle(aros, (255, 228, 160, al), (int(self.cx*SS), int(self.cy*SS)), int(a*rr*0.70*SS), g)
        self._fondo.blit(pygame.transform.smoothscale(aros, (W, H)), (0, 0))

        rng = random.Random(21)
        self._estrellas = []
        for _ in range(16):
            an, d = rng.uniform(0, math.tau), rng.uniform(0.95, 1.6)
            self._estrellas.append((self.cx + math.cos(an)*d*a, self.cy + math.sin(an)*d*a*0.62,
                                    a*rng.uniform(0.025, 0.065), rng.uniform(0, math.tau)))

        # Esclerótica
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        dx, dy = (x - self.cx) / a, (y - self.cy) / a
        sombra = np.clip(dx*dx*0.75 + dy*dy*1.9, 0, 1)
        self._esclera = _rgba(253 - 62*sombra, 244 - 95*sombra, 224 - 130*sombra, np.full_like(dx, 255))

        # Iris de vitral
        self.ir = ir = int(a * 0.43 * self.escala_iris / 0.84)
        y, x = np.mgrid[-ir*SS:ir*SS, -ir*SS:ir*SS].astype(np.float32) / (ir*SS)
        rad = np.sqrt(x*x + y*y)
        ang = np.arctan2(y, x)
        # red de hojas: dos familias de espirales que se cruzan
        giro = 2.6 * np.log(rad + 0.12)
        l1 = np.abs(np.sin(9*ang + 4.5*giro))
        l2 = np.abs(np.sin(9*ang - 4.5*giro))
        aro = np.abs(rad - 0.66) * 30
        plomo = np.clip(np.minimum(np.minimum(l1, l2) * 6.0, aro), 0, 1)
        celda = np.floor((9*ang + 4.5*giro)/math.pi) * 12.9 + np.floor((9*ang - 4.5*giro)/math.pi) * 78.2
        tono = np.mod(np.sin(celda) * 43758.5, 1.0)
        centro = np.exp(-(rad/0.48) ** 2)
        limbo = np.clip((rad - 0.82) / 0.18, 0, 1)
        r = 232 + 23*tono + 25*centro
        g = 190 + 48*tono + 45*centro
        b = 105 + 100*tono + 55*centro
        # tintes de ópalo (rosa y aguamarina) repartidos por los cristales
        banda = np.exp(-((rad - 0.72) / 0.22) ** 2)
        rosa = banda * (tono > 0.72)
        agua = banda * (tono < 0.28)
        r = r + 8*rosa - 62*agua
        g = g - 34*rosa + 14*agua
        b = b + 22*rosa + 80*agua
        fibras = np.abs(np.cos(ang*24)) ** 14 * np.exp(-((rad - 0.38) / 0.16) ** 2)
        r, g, b = r + 40*fibras, g + 45*fibras, b + 40*fibras
        def mezcla(v, linea, borde):
            v = v*plomo + linea*(1 - plomo)
            return v*(1 - limbo) + borde*limbo
        self._iris = _rgba(mezcla(r, 158, 108), mezcla(g, 112, 76), mezcla(b, 50, 34),
                           np.clip((1.0 - rad) * ir*SS*0.5, 0, 1) * 255)

        self._nucleo = _resplandor(max(8, int(ir*0.55)), (255, 250, 220), 255)
        self._zona = pygame.Rect(int(self.cx - a) - 4, int(self.cy - a*0.60),
                                 int(2*a) + 8, int(a*1.10)).clip((0, 0, W, H))
        self._lienzo = pygame.Surface(self._zona.size, pygame.SRCALPHA)
        self._aura = _resplandor(max(8, int(a*1.1)), (255, 225, 150), 110)
        for i in range(25):  # prepara el parpadeo para que no dé tirones
            self._parpados(i / 24)
            self._sombra(i / 24)

    def _adornar(self):
        """Filigrana dorada en espejo, arriba y abajo del ojo."""
        W, H = self.tam
        a, k = self.a, SS
        capa = pygame.Surface((W*k, H*k), pygame.SRCALPHA)
        def pt(x, y):
            return ((self.cx + x*a) * k, (self.cy + y*a) * k)
        for sy, alto in ((-1, 0.78), (1, 0.68)):
            for sx in (-1, 1):
                for p0, p1, p2, g in (((0.0, alto), (0.18, alto - 0.20), (0.52, alto - 0.08), 0.022),
                                      ((0.52, alto - 0.08), (0.66, alto + 0.01), (0.52, alto + 0.04), 0.012),
                                      ((0.08, alto - 0.06), (0.34, alto + 0.10), (0.30, alto - 0.04), 0.014),
                                      ((0.0, alto), (0.02, alto + 0.10), (0.16, alto + 0.14), 0.012)):
                    _pelo(capa, (255, 232, 170, 210), pt(p0[0]*sx, p0[1]*sy), pt(p1[0]*sx, p1[1]*sy),
                          pt(p2[0]*sx, p2[1]*sy), a*g*k, 24)
            rombo = [pt(0, sy*(alto - 0.09)), pt(0.035, sy*alto), pt(0, sy*(alto + 0.11)), pt(-0.035, sy*alto)]
            pygame.draw.polygon(capa, (255, 246, 214, 235), rombo)
        self._fondo.blit(pygame.transform.smoothscale(capa, (W, H)), (0, 0))

    def _sombra(self, abre):
        """Máscara del ojo y sombra suave bajo el párpado superior."""
        if abre not in self._cache_sombra:
            W, H = self.tam
            a = self.a
            mascara = pygame.Surface((W, H), pygame.SRCALPHA)
            pygame.draw.polygon(mascara, (255, 255, 255, 255),
                                self._borde(abre, True, k=1) + self._borde(abre, False, k=1)[::-1])
            chico = pygame.Surface((W//4, H//4), pygame.SRCALPHA)
            borde = self._borde(abre, True, a*0.03, k=0.25)
            for grosor, al in ((0.22, 45), (0.14, 55), (0.07, 70)):
                pygame.draw.lines(chico, (120, 74, 36, al), False, borde, max(1, int(a*grosor/4)))
            suave = pygame.transform.smoothscale(pygame.transform.smoothscale(chico, (W//10, H//10)), (W, H))
            self._cache_sombra[abre] = (mascara.subsurface(self._zona).copy(), suave.subsurface(self._zona).copy())
        return self._cache_sombra[abre]

    def _parpados(self, abre):
        """Piel, delineado y pestañas para una apertura dada (cacheado)."""
        if abre in self._cache_lids:
            return self._cache_lids[abre]
        W, H = self.tam
        a, k = self.a, SS
        s = pygame.Surface((W*k, H*k), pygame.SRCALPHA)
        sup = self._borde(abre, True)
        inf = self._borde(abre, False)

        # Piel luminosa en capas suaves
        for i in range(12, 0, -1):
            f = i / 12.0
            alto = self._borde(1.0, True, -a*0.31*f)
            pygame.draw.polygon(s, (int(240 - 40*f), int(210 - 55*f), int(160 - 65*f), int(250 - 170*f)),
                                sup + alto[::-1])
        for i in range(8, 0, -1):
            f = i / 8.0
            bajo = self._borde(abre, False, a*0.14*f)
            pygame.draw.polygon(s, (int(238 - 40*f), int(206 - 55*f), int(156 - 60*f), int(220 - 180*f)),
                                inf + bajo[::-1])

        if abre < 0.98:  # piel del párpado que baja
            abierto = self._borde(1.0, True)
            pygame.draw.polygon(s, (214, 172, 116, 245), abierto + sup[::-1])
            for j in (0.3, 0.6):
                medio = [(x, y + (z[1] - y)*j) for (x, y), z in zip(abierto, sup)]
                pygame.draw.lines(s, (240, 208, 150, 150), False, medio, k*2)

        # Pliegues y delineado
        pygame.draw.lines(s, (150, 105, 52, 170), False, self._borde(abre, True, -a*0.14)[3:-3], int(2.2*k))
        pygame.draw.lines(s, (255, 236, 184, 190), False, self._borde(abre, True, -a*0.17)[5:-5], k)
        pygame.draw.lines(s, (122, 82, 38, 255), False, sup, max(2, int(a*0.022*k)))
        pygame.draw.lines(s, (172, 126, 66, 230), False, inf, max(2, int(a*0.012*k)))

        # Pestañas
        rng = random.Random(7)
        for superior, n, base_largo in ((True, 130, 0.34), (False, 76, 0.16)):
            signo = -1 if superior else 1
            for i in range(n):
                u = -0.86 + 1.84 * i / (n - 1) + rng.uniform(-0.012, 0.012)
                u = min(0.98, u)
                largo = a * base_largo * (0.45 + 0.55*(u + 1)/2) * rng.uniform(0.7, 1.15)
                x0 = (self.cx + u*a) * k
                y0 = self._curva(u, abre, superior) * k
                lado = (u*0.75 + 0.12) * largo * k
                p1 = (x0 + lado*0.35, y0 + signo*largo*k*0.75)
                p2 = (x0 + lado*1.25, y0 + signo*largo*k*(0.82 if superior else 0.70))
                color = rng.choice(((150, 104, 48, 235), (196, 148, 76, 225), (240, 208, 136, 215)))
                _pelo(s, color, (x0, y0), p1, p2, a*0.012*k)
                if superior and i % 9 == 4:
                    pygame.draw.circle(s, (255, 250, 222, 240), p2, max(2, int(a*0.009*k)))

        surf = pygame.transform.smoothscale(s, (W, H))
        caja = surf.get_bounding_rect()
        self._cache_lids[abre] = (surf.subsurface(caja).copy(), caja.topleft)
        return self._cache_lids[abre]

    # ---------- cuadro ----------
    def _halo_vivo(self, pantalla, ahora, poder):
        """Adornos giratorios dibujados en cada cuadro: movimiento continuo."""
        a, cx, cy = self.a, self.cx, self.cy
        def p(r, an):
            return (cx + math.cos(an)*a*r, cy + math.sin(an)*a*r)
        giro = -math.radians(ahora*2.5 + poder*20)
        for i in range(16):
            an = giro + i*math.tau/16
            pygame.draw.polygon(pantalla, (226, 200, 140), [p(1.04, an), p(0.98, an+0.018), p(0.94, an), p(0.98, an-0.018)])
            pygame.draw.circle(pantalla, (255, 248, 215), p(0.952, an), a*0.012)
        for i in range(64):
            an = giro + i*math.tau/64
            pygame.draw.aaline(pantalla, (205, 180, 122), p(0.96, an), p(0.99, an))
        giro = math.radians(ahora*4 + poder*40)
        for i in range(24):
            an = giro + i*math.tau/24
            pygame.draw.aalines(pantalla, (196, 168, 112), True,
                                [p(1.10, an), p(0.99, an+0.065), p(0.88, an), p(0.99, an-0.065)])
            pygame.draw.circle(pantalla, (255, 246, 214), p(1.13, an), a*0.007 + 1)

    def dibujar(self, pantalla, mx, my, abre, pupila, ahora, audio=0.0):
        W, H = pantalla.get_size()
        if (W, H) != self.tam:
            self._preparar(W, H)

        poder = self._fase(ahora)
        self.animation_power = poder
        abre = round(max(0.0, min(1.0, float(abre))) * 24) / 24
        pupila = max(0.25, min(1.25, float(pupila)))
        a, ir = self.a, self.ir
        centro = (int(self.cx), int(self.cy))

        pantalla.blit(self._fondo, (0, 0))
        self._aura.set_alpha(int(150 + 105*poder))
        pantalla.blit(self._aura, self._aura.get_rect(center=centro))
        self._halo_vivo(pantalla, ahora, poder)

        # Interior del ojo, recortado por los párpados
        zona = self._zona
        ojo = self._lienzo
        ojo.blit(self._esclera, (0, 0), zona)
        ix = int(self.cx + mx*a*0.16) - zona.x
        iy = int(self.cy - a*0.035 + my*a*0.08) - zona.y
        clave = int(ir*2 * (1.0 + 0.05*poder))
        iris = self._cache_iris.get(clave)
        if iris is None:
            iris = self._cache_iris[clave] = pygame.transform.smoothscale(self._iris, (clave, clave))
        ojo.blit(iris, iris.get_rect(center=(ix, iy)))

        pr = max(5, int(ir * 0.30 * pupila))
        pygame.draw.circle(ojo, (150, 106, 44), (ix, iy), pr + max(2, ir // 22))
        pygame.draw.circle(ojo, (84, 56, 22), (ix, iy), pr)
        luz = pygame.transform.smoothscale(self._nucleo, (pr*3, pr*3))
        luz.set_alpha(int(min(255, 170 + 85*max(poder, audio))))
        ojo.blit(luz, luz.get_rect(center=(ix, iy)))

        # Reflejos
        for ox, oy, rr, al in ((-0.34, -0.36, 0.17, 245), (0.30, 0.28, 0.07, 200), (-0.12, -0.50, 0.05, 220)):
            r = max(2, int(ir*rr))
            g = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(g, (255, 255, 250, al), (r, r), r)
            ojo.blit(g, (int(ix + ir*ox) - r, int(iy + ir*oy) - r))

        # Lagrimal
        pygame.draw.ellipse(ojo, (228, 178, 140),
                            (int(self.cx - a*0.99) - zona.x, int(self.cy + a*0.035) - zona.y, int(a*0.17), int(a*0.09)))

        mascara, sombra = self._sombra(abre)
        ojo.blit(sombra, (0, 0))
        ojo.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        pantalla.blit(ojo, zona)

        pantalla.blit(*self._parpados(abre))
        self._actualizar_particulas(pantalla, ahora, poder)

        # Estrellas que titilan
        for x, y, tam, fase in self._estrellas:
            br = max(0.0, math.sin(ahora*1.7 + fase)) ** 3
            L = tam * (br + 0.4*poder)
            if L < 2:
                continue
            f = L * 0.14
            pygame.draw.polygon(pantalla, (255, 249, 222),
                                [(x, y-L), (x+f, y-f), (x+L, y), (x+f, y+f),
                                 (x, y+L), (x-f, y+f), (x-L, y), (x-f, y-f)])

        # Resplandor: solo brillan las zonas más claras
        chico = pygame.transform.smoothscale(pantalla, (W//8, H//8))
        chico.fill((212, 212, 212), special_flags=pygame.BLEND_RGB_SUB)
        pantalla.blit(pygame.transform.smoothscale(chico, (W, H)), (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        if audio > 0.025:
            pygame.draw.circle(pantalla, (255, 232, 170), centro, int(a*(1.14 + 0.08*audio)),
                               max(1, min(3, int(audio*8))))

        estado = "DESPERTANDO" if poder > 0.08 else "OBSERVANDO"
        pantalla.blit(self.ui.render(f"{NOMBRE}  //  {estado}", True, (255, 232, 172)), (14, H - 24))

    def _actualizar_particulas(self, pantalla, ahora, poder):
        """Motas de luz dorada que ascienden y se desvanecen."""
        limite = 45 if poder > 0.08 else 26
        if ahora - self.ultimo_spawn >= 0.12 and len(self.particulas) < limite:
            self.ultimo_spawn = ahora
            self.particulas.append((ahora, random.uniform(3.0, 5.5),
                                    self.cx + random.uniform(-1.4, 1.4)*self.a,
                                    self.cy + random.uniform(-0.5, 0.9)*self.a,
                                    random.choice((3, 4, 5, 8))))
        self.particulas = [p for p in self.particulas if ahora - p[0] < p[1]]
        for nace, vida, x, y, r in self.particulas:
            edad = max(0.0, ahora - nace)
            mota = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            al = int(230 * math.sin(math.pi * edad / vida))
            pygame.draw.circle(mota, (255, 226, 150, al // 4), (r, r), r)
            pygame.draw.circle(mota, (255, 250, 225, al), (r, r), max(1, r // 3))
            pantalla.blit(mota, (int(x) - r, int(y - edad*self.a*0.05) - r))
