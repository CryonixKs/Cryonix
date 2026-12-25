"""Tema RELOJERO: ojo mecánico de latón. Al despertar, el tiempo retrocede."""
import math, random
import pygame


def _p(cx, cy, r, a):
    return (cx + math.cos(a)*r, cy + math.sin(a)*r)


def _luz(radio, color):
    """Resplandor radial para sumar con BLEND_RGB_ADD."""
    s = pygame.Surface((radio*2, radio*2))
    for i in range(40, 0, -1):
        f = (1 - i/41)**2
        pygame.draw.circle(s, [int(v*f) for v in color], (radio, radio), radio*i/40)
    return s


def _engrane(s, c, r, dientes, giro, color, rayos=5):
    cx, cy = c
    pts = []
    for i in range(dientes):
        a = giro + i*math.tau/dientes
        paso = math.tau/dientes
        for f, k in ((0.0, 0.88), (0.2, 1.0), (0.5, 1.0), (0.7, 0.88)):
            pts.append(_p(cx, cy, r*k, a + f*paso))
    pygame.draw.polygon(s, color, pts)
    oscuro = tuple(v//4 for v in color)
    pygame.draw.circle(s, oscuro, c, r*0.68)
    for i in range(rayos):
        pygame.draw.line(s, color, c, _p(cx, cy, r*0.72, giro + i*math.tau/rayos), max(2, int(r*0.09)))
    pygame.draw.circle(s, color, c, r*0.22)
    pygame.draw.circle(s, oscuro, c, r*0.09)
    pygame.draw.aalines(s, (255, 222, 160), True, pts)
    claro = tuple(min(255, int(v*1.3)) for v in color)
    pygame.draw.circle(s, claro, c, r*0.77, max(1, int(r*0.025)))
    pygame.draw.arc(s, (255, 236, 190), (cx - r*0.84, cy - r*0.84, r*1.68, r*1.68), 1.6, 2.9, 2)
    for i in range(rayos):
        tornillo = _p(cx, cy, r*0.78, giro + (i + 0.5)*math.tau/rayos)
        pygame.draw.circle(s, oscuro, tornillo, r*0.045)
        pygame.draw.circle(s, claro, tornillo, r*0.022)


class TemaRelojero:
    def __init__(self, escala_iris=0.84):
        self.tam = None
        self.inicio, self.proxima = -99.0, None

    def despertar(self, ahora):
        self.inicio = ahora

    def _preparar(self, W, H):
        self.tam = (W, H)
        self.cx, self.cy = W//2, H//2
        self.a = min(W*0.36, H*0.60)
        self.ui = pygame.font.SysFont("consolas,monospace", 13, bold=True)
        self.fondo = pygame.Surface((W, H))
        self.fondo.fill((20, 13, 8))
        rng = random.Random(4)
        for _ in range(22):
            _engrane(self.fondo, (rng.randrange(W), rng.randrange(H)), rng.uniform(0.1, 0.35)*self.a,
                     rng.randrange(10, 22), rng.random(), rng.choice(((58, 40, 22), (72, 48, 24), (48, 34, 24))))
        a = self.a
        sombra = pygame.Surface((W, H))
        sombra.fill((70, 62, 55))
        sombra.blit(_luz(int(max(W, H)*0.65), (185, 175, 160)), (W//2 - int(max(W, H)*0.65), H//2 - int(max(W, H)*0.65)),
                    special_flags=pygame.BLEND_RGB_ADD)
        self.fondo.blit(sombra, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        self.fondo.blit(_luz(int(a*1.1), (90, 52, 14)), (self.cx - int(a*1.1), self.cy - int(a*1.1)),
                        special_flags=pygame.BLEND_RGB_ADD)
        for r in (0.64, 0.77, 0.90):
            pygame.draw.circle(self.fondo, (150, 108, 56), (self.cx, self.cy), a*r, 2)
        romana = pygame.font.SysFont("georgia,timesnewroman,serif", max(12, int(a*0.075)), bold=True)
        for i, n in enumerate("XII I II III IV V VI VII VIII IX X XI".split()):
            txt = romana.render(n, True, (255, 216, 144))
            self.fondo.blit(txt, txt.get_rect(center=_p(self.cx, self.cy, a*0.835, i*math.tau/12 - math.pi/2)))
        self.globo = pygame.Surface((W, H), pygame.SRCALPHA)
        self.globo.fill((24, 15, 10))
        self.globo.blit(_luz(int(a*0.8), (110, 72, 34)), (self.cx - int(a*0.8), self.cy - int(a*0.8)),
                        special_flags=pygame.BLEND_RGB_ADD)
        self.aura = _luz(int(a*0.2), (150, 90, 20))

    def _parpado(self, abre, signo):
        a = self.a
        alto = a*(0.52 if signo < 0 else 0.42)*abre
        return [(self.cx + u*a, self.cy + signo*alto*(1 - u*u)**0.8) for u in (i/30 - 1 for i in range(61))]

    def dibujar(self, pantalla, mx, my, abre, pupila, ahora, audio=0.0):
        if pantalla.get_size() != self.tam:
            self._preparar(*pantalla.get_size())
        W, H = self.tam
        a, cx, cy = self.a, self.cx, self.cy
        abre = max(0.02, min(1.0, abre))
        if self.proxima is None:
            self.proxima = ahora + 20
        if ahora >= self.proxima:
            self.despertar(ahora)
            self.proxima = ahora + random.uniform(30, 45)
        s = ahora - self.inicio
        activo = 0 <= s <= 6
        self.animation_power = max(0.0, min(1.0, s / 0.65, (6.0 - s) / 1.1)) if activo else 0.0
        # avanza a golpes de segundero; al despertar retrocede rápido
        tic = math.floor(ahora) + min(1.0, (ahora % 1)*6)
        if activo:
            tic -= 40*math.sin(math.pi*s/12)**2

        pantalla.blit(self.fondo, (0, 0))
        ojo = pygame.Surface((W, H), pygame.SRCALPHA)
        ojo.blit(self.globo, (0, 0))
        c = (int(cx + mx*a*0.14), int(cy + my*a*0.08))
        _engrane(ojo, c, a*0.47, 36, tic*0.10, (176, 126, 58), 8)
        _engrane(ojo, c, a*0.33, 24, -tic*0.17, (214, 164, 82), 6)
        _engrane(ojo, c, a*0.22, 16, tic*0.26, (150, 92, 50), 4)
        for i in range(12):  # rubíes
            joya = _p(*c, a*0.395, tic*0.10 + i*math.tau/12)
            pygame.draw.circle(ojo, (255, 214, 140), joya, a*0.022)
            pygame.draw.circle(ojo, (190, 24, 52), joya, a*0.016)
            pygame.draw.circle(ojo, (255, 170, 180), (joya[0] - a*0.005, joya[1] - a*0.005), a*0.005)
        ojo.blit(self.aura, self.aura.get_rect(center=c), special_flags=pygame.BLEND_RGB_ADD)
        pr = a*0.13*max(0.4, min(1.25, pupila)) * (1 + 0.15*audio)
        pygame.draw.circle(ojo, (8, 5, 3), c, pr)
        pygame.draw.circle(ojo, (255, 214, 130), c, pr, 2)
        for largo, vel, g in ((0.95, 0.105, 2), (0.65, 0.009, 4)):
            pygame.draw.line(ojo, (255, 236, 190), c, _p(*c, pr*largo, tic*vel - math.pi/2), g)
        pygame.draw.circle(ojo, (255, 245, 215), (c[0] - a*0.11, c[1] - a*0.13), a*0.028)

        sup, inf = self._parpado(abre, -1), self._parpado(abre, 1)
        mascara = pygame.Surface((W, H), pygame.SRCALPHA)
        pygame.draw.polygon(mascara, (255, 255, 255), sup + inf[::-1])
        ojo.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        pantalla.blit(ojo, (0, 0))
        for signo, borde, largo in ((-1, sup, 0.17), (1, inf, 0.08)):
            for i in range(5, 58, 4):  # pestañas como manecillas
                x, y = borde[i]
                u = i/30 - 1
                an = signo*math.pi/2 - signo*u*0.75
                punta = _p(x, y, a*largo*(1 if i % 8 == 5 else 0.65), an)
                pygame.draw.line(pantalla, (206, 156, 82), (x, y), punta, 3)
                pygame.draw.circle(pantalla, (255, 224, 160), punta, a*0.011, 2)
        for borde in (sup, inf):
            pygame.draw.lines(pantalla, (120, 82, 40), False, borde, max(6, int(a*0.05)))
            pygame.draw.aalines(pantalla, (255, 214, 140), False, borde)
            for punto in borde[4::6]:
                pygame.draw.circle(pantalla, (240, 200, 130), punto, a*0.013)

        # esfera de reloj alrededor
        for i in range(60):
            an = i*math.tau/60 + (tic*0.02 if activo else 0)
            pygame.draw.aaline(pantalla, (190, 144, 78), _p(cx, cy, a*(0.70 if i % 5 else 0.66), an),
                               _p(cx, cy, a*0.74, an))
        for i in range(30):  # chispas
            x = cx + math.sin(i*7.3)*a*1.25 + math.sin(ahora + i)*8
            y = cy + a*0.8 - ((ahora*(14 + i % 5*6) + i*53) % (a*1.6))
            pygame.draw.circle(pantalla, (255, 204, 110), (x, y), 1 + i % 2)
        chico = pygame.transform.smoothscale(pantalla, (W//8, H//8))
        chico.fill((150, 150, 150), special_flags=pygame.BLEND_RGB_SUB)
        pantalla.blit(pygame.transform.smoothscale(chico, (W, H)), (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        estado = "RETROCEDIENDO" if activo else "OBSERVANDO"
        pantalla.blit(self.ui.render("RELOJERO  //  " + estado, True, (255, 218, 150)), (14, H - 24))
