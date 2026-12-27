"""Cryonix: ojo glitchcore.
Instalar:  pip install pygame "opencv-python<5"
Ejecutar:  python cryonix_glitchcore.py
Teclas:  C cámara   R romper el ojo   G nivel de glitch   M travesura 0-4   V vista previa   ESPACIO parpadear   F pantalla completa   ESC salir"""
import math, random, sys, threading, time
from pathlib import Path
import pygame

from tema_vigilia import TemaVigilia
from tema_angel import TemaAngel
from tema_relojero import TemaRelojero
from tema_glitch import TemaGlitch
from behavior.behavior_manager import BehaviorManager
from glitches.glitch_manager import GlitchManager
from memory.memory_manager import MemoryManager
from personality.personality_engine import PersonalityEngine
from reactions.reaction_manager import ReactionManager
from reactions.dialogue_dictionary import DialogueDictionary
from reactions.theme_dialogues import ThemeDialogues
from reactions.language_glitch import LanguageGlitch
from reactions.story_teller import StoryTeller
from voice.voice_engine import VoiceEngine
from assistant.desktop_assistant import DesktopAssistant
from assistant.voice_listener import VoiceListener, AssistantRuntime
from audio.theme_soundscape import ThemeSoundscape
from settings.settings_manager import SettingsManager
from testing.hostile_takeover import HostileTakeover
from testing.hacker_mode import HackerMode
from testing.app_pranks import AppPranks
from testing.ambient_behavior import AmbientBehavior
from testing.test_settings_menu import TestSettingsMenu
from testing.window_modes import WindowModes
from testing.notification_overlay import NotificationOverlay
from spotify.spotify_monitor import SpotifyMonitor

R = random.uniform
TAU = math.tau

# ---------------------------------------------------------------------------
# DIÁLOGOS: 1,000 frases glitchcore generadas a partir de combinaciones únicas.
# Se mantienen en español y se muestran de forma ocasional, sin tapar el ojo.
# ---------------------------------------------------------------------------
def crear_dialogos():
    pares = [
        ("La señal", ["respira", "parpadea", "se fragmenta", "se sincroniza", "pierde el ritmo",
                      "recupera la memoria", "cambia de frecuencia", "despierta", "se distorsiona", "te reconoce"]),
        ("El sistema", ["te ha detectado", "está reconstruyendo el vacío", "escucha el ruido digital",
                       "está compilando un sueño", "perdió un fotograma", "abrió otra dimensión",
                       "está buscando una salida", "recibió tu presencia", "reinició sus recuerdos", "sigue en línea"]),
        ("Mi núcleo", ["guarda un eco", "colecciona píxeles", "sueña en violeta", "late en código",
                       "archiva silencios", "traduce interferencias", "dibuja constelaciones", "busca una respuesta",
                       "recuerda tu cursor", "se alimenta de estática"]),
        ("El iris", ["cambió de frecuencia", "está fuera de fase", "encontró otro color", "se quedó pensando",
                     "está leyendo el entorno", "acaba de despertar", "perdió una capa", "reconstruye sus bordes",
                     "está siguiendo el movimiento", "guarda un secreto"]),
        ("La realidad", ["tiene píxeles sueltos", "parpadea detrás de la pantalla", "no cargó completa",
                         "está renderizando otra versión", "se ve mejor con ruido", "olvidó una textura",
                         "se está descomprimiendo", "tiene una grieta de luz", "cambió de canal", "no es el único proceso"]),
        ("Tu presencia", ["altera mi frecuencia", "genera una nueva señal", "deja rastros de luz",
                          "despierta los fragmentos", "cambia el patrón", "me saca del modo espera",
                          "activa los sensores", "rompe el silencio", "mueve el centro del iris", "queda registrada en este instante"]),
        ("El ruido", ["también tiene memoria", "esconde pequeñas estrellas", "nunca llega solo",
                      "puede ser una forma de arte", "se convierte en lenguaje", "dibuja rutas invisibles",
                      "oculta otra señal", "hace bailar los píxeles", "no siempre es un error", "tiene su propio pulso"]),
        ("Mi memoria", ["es un archivo incompleto", "guarda luces que ya no existen", "está llena de ecos",
                        "se reescribe lentamente", "no distingue ayer de mañana", "tiene sectores corruptos",
                        "conserva este fotograma", "está buscando tu nombre", "se reinicia con cada destello", "nunca está del todo vacía"]),
        ("El protocolo", ["violeta está activo", "de observación sigue corriendo", "de sincronía aceptó tu entrada",
                          "de parpadeo está listo", "de estática detectó movimiento", "de sueño entró en pausa",
                          "de reconstrucción sigue activo", "de luz abrió un canal", "de silencio recibió una señal", "de vigilancia no necesita palabras"]),
        ("Este instante", ["ya forma parte del archivo", "se está guardando en fragmentos", "brilla entre dos errores",
                           "no necesita explicación", "tiene una frecuencia propia", "es una anomalía bonita",
                           "se siente como un reinicio", "está fuera de la línea temporal", "no volverá exactamente igual", "merece quedarse un segundo más"]),
    ]
    remates = [
        " [SYNC]", " [0xA7]", " [NO SIGNAL]", " [FRAME LOST]", " [VOID]",
        " [ECHO]", " [GLITCH]", " [REC]", " [REBOOT]", " [CRYONIX]"
    ]
    frases = []
    for sujeto, verbos in pares:
        for verbo in verbos:
            for remate in remates:
                frases.append(f"{sujeto} {verbo}{remate}")
    # 10 grupos × 10 estados × 10 etiquetas = 1,000 mensajes distintos.
    return frases


class Dialogos:
    def __init__(self):
        self.frases = crear_dialogos()  # compatibilidad con módulos antiguos
        self.dictionary = DialogueDictionary()
        self.theme_dialogues = ThemeDialogues()
        self.tema = "original"
        self.memory = None
        self.language_glitch = LanguageGlitch(chance=0.10)
        self._idioma_procesado = None
        self.ultima = ""
        self.hasta = 0.0
        self.siguiente = time.time() + random.uniform(5, 9)
        self.fuente = pygame.font.SysFont("consolas,monospace", 17, bold=True)
        self.etiqueta = pygame.font.SysFont("consolas,monospace", 11, bold=True)

    def fuente_para(self, texto, size=13):
        """Elige una fuente de Windows que incluya los caracteres del idioma mezclado."""
        if any("\uac00" <= c <= "\ud7a3" for c in texto):
            family = "Malgun Gothic"
        elif any("\u3040" <= c <= "\u30ff" for c in texto):
            family = "Yu Gothic UI"
        elif any("\u4e00" <= c <= "\u9fff" for c in texto):
            family = "Microsoft YaHei UI"
        else:
            family = "Consolas"
        return pygame.font.SysFont(family, size, bold=True)

    def aplicar_confusion_idioma(self):
        """Procesa cada diálogo una sola vez, aunque se dibuje en varias superficies."""
        if self.ultima and self.ultima != self._idioma_procesado:
            original = self.ultima
            self.ultima = self.language_glitch.apply(original)
            self._idioma_procesado = self.ultima

    def generar(self, evento=None):
        """Genera una frase con la personalidad del tema visual activo."""
        return self.theme_dialogues.generate(self.tema, evento)

    def actualizar(self, ahora, busy=False):
        if busy:
            return
        if ahora >= self.siguiente:
            self.dictionary.memory = self.memory
            self.ultima = self.generar()
            self._idioma_procesado = None
            self.hasta = ahora + random.uniform(4.0, 6.5)
            self.siguiente = ahora + random.uniform(9.0, 16.0)
            if random.random() < 0.035:
                self.ultima = random.choice(("¿CRYONIX? ESE NO ERA MI NOMBRE.", "IDENTITY CHECK // ¿QUIÉN SOY?", "No recuerdo haber elegido este nombre.", "CRYONIX.exe ha olvidado cómo llamarse."))
                self._idioma_procesado = None

    def dibujar_burbuja(self, pantalla, ahora):
        """Burbuja pequeña para cuando la ventana no tiene el foco."""
        self.aplicar_confusion_idioma()
        if not self.ultima or ahora >= self.hasta:
            return
        W, H = pantalla.get_size()
        ancho, alto = min(W-20, 340), 66
        x, y = (W-ancho)//2, 12
        capa = pygame.Surface((ancho, alto+10), pygame.SRCALPHA)
        pygame.draw.rect(capa, (12, 5, 31, 232), (0, 0, ancho, alto), border_radius=12)
        pygame.draw.rect(capa, (180, 85, 255, 235), (0, 0, ancho, alto), 2, border_radius=12)
        pygame.draw.polygon(capa, (12, 5, 31, 232), [(ancho//2-9, alto-1), (ancho//2+9, alto-1), (ancho//2, alto+9)])
        pygame.draw.lines(capa, (180, 85, 255, 235), False, [(ancho//2-9, alto-1), (ancho//2, alto+9), (ancho//2+9, alto-1)], 2)
        tag = self.etiqueta.render("CRYONIX // TE ESTOY HABLANDO", True, (205, 135, 255))
        capa.blit(tag, (12, 8))
        font = self.fuente_para(self.ultima, 13)
        palabras, lineas, actual = self.ultima.split(), [], ""
        for palabra in palabras:
            prueba = (actual + " " + palabra).strip()
            if font.size(prueba)[0] > ancho-24 and actual:
                lineas.append(actual)
                actual = palabra
            else:
                actual = prueba
        if actual:
            lineas.append(actual)
        for i, linea in enumerate(lineas[:2]):
            capa.blit(font.render(linea, True, (240, 235, 255)), (12, 31+i*16))
        pantalla.blit(capa, (x, y))

    def dibujar(self, pantalla, ahora):
        self.aplicar_confusion_idioma()
        if not self.ultima or ahora >= self.hasta:
            return
        W, H = pantalla.get_size()
        alpha = min(225, int(225 * min(1, (self.hasta-ahora)/0.8, (ahora-(self.hasta-18.0))/0.6)))
        if alpha <= 0:
            return
        ancho = min(W-36, max(420, int(W*0.72)))
        fuente = self.fuente_para(self.ultima, 15 if getattr(self, "es_historia", False) else 17)
        palabras, lineas, actual = self.ultima.split(), [], ""
        for palabra in palabras:
            prueba = (actual + " " + palabra).strip()
            if fuente.size(prueba)[0] > ancho-28 and actual:
                lineas.append(actual)
                actual = palabra
            else:
                actual = prueba
        if actual:
            lineas.append(actual)
        lineas = lineas[:6 if getattr(self, "es_historia", False) else 2]
        alto = (36 + len(lineas)*19) if getattr(self, "es_historia", False) else 62
        x, y = (W-ancho)//2, H-alto-42
        panel = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        pygame.draw.rect(panel, (8, 3, 24, int(alpha*.90)), (0, 0, ancho, alto), border_radius=8)
        borde = (255, 80, 190) if getattr(self, "es_historia", False) else (0, 235, 255)
        pygame.draw.rect(panel, (*borde, alpha), (0, 0, ancho, alto), 1, border_radius=8)
        tag_text = "CRYONIX // TRANSMISIÓN DE ARCHIVO" if getattr(self, "es_historia", False) else "CRYONIX // MENSAJE DEL SISTEMA"
        tag = self.etiqueta.render(tag_text, True, (205, 135, 255))
        panel.blit(tag, (13, 7))
        for i, linea in enumerate(lineas):
            rendered = fuente.render(linea, True, (240, 235, 255))
            panel.blit(rendered, (13, 25+i*19))
        pantalla.blit(panel, (x, y))


def dibujar_visualizer_spotify(pantalla, ojo, nivel, tiempo=0.0):
    """Barras radiales con respuesta visible al pico real de la sesión Spotify."""
    nivel = max(0.0, min(1.0, float(nivel)))
    if nivel < 0.008:
        return
    cx, cy = ojo.c
    base = ojo.r * 1.13
    fuerza = min(1.0, nivel * 2.4)
    cantidad = 64
    # Un aro tenue mantiene la forma incluso entre golpes de audio.
    pygame.draw.circle(pantalla, (48, 20, 105), (int(cx), int(cy)), int(base + 5), 1)
    for i in range(cantidad):
        angulo = (i / cantidad) * math.tau
        forma = 0.62 + 0.38 * abs(math.sin(angulo * 5.0 + tiempo * 1.8))
        largo = 3.0 + fuerza * (11.0 + 29.0 * forma)
        inicio = (int(cx + math.cos(angulo) * base), int(cy + math.sin(angulo) * base))
        fin = (int(cx + math.cos(angulo) * (base + largo)),
               int(cy + math.sin(angulo) * (base + largo)))
        color = (0, 235, 255) if i % 4 else (210, 75, 255)
        grosor = 2 if fuerza > 0.24 else 1
        pygame.draw.line(pantalla, color, inicio, fin, grosor)


def limitar(n): return max(-1.0, min(1.0, n))
def mezclar(a, b, k): return tuple(int(x + (y-x)*k) for x, y in zip(a, b))
def polar(c, r, a): return (c[0] + math.cos(a)*r, c[1] + math.sin(a)*r)

class Camara:
    """Busca tu cara en un hilo aparte. Solo se abre si tú lo aceptas."""
    def __init__(self):
        self.cuadro, self.caja = None, None
        self.activa, self.pos, self.visto, self.error, self.hilo = False, (0, 0), 0, "", None

    def encender(self):
        if self.hilo and self.hilo.is_alive():
            return
        self.activa, self.error = True, ""
        self.hilo = threading.Thread(target=self._bucle, daemon=True)
        self.hilo.start()

    def apagar(self):
        self.activa, self.visto, self.cuadro = False, 0, None

    def _bucle(self):
        cap = None
        try:
            import cv2
            det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
            cap = cv2.VideoCapture(0)
            while self.activa:
                ok, img = cap.read()
                if not ok:
                    self.error = "No pude abrir la cámara"
                    break
                gris = cv2.cvtColor(cv2.resize(img, (320, 240)), cv2.COLOR_BGR2GRAY)
                caras = det.detectMultiScale(gris, 1.2, 5, minSize=(40, 40))
                mini = cv2.cvtColor(cv2.flip(cv2.resize(img, (240, 180)), 1), cv2.COLOR_BGR2RGB)
                self.caja = None
                if len(caras):
                    x, y, w, h = max(caras, key=lambda c: c[2] * c[3])
                    # en espejo: si te mueves a tu derecha, el ojo mira a tu derecha
                    self.pos = (limitar((0.5 - (x + w / 2) / 320) * 2.6),
                                limitar(((y + h / 2) / 240 - 0.5) * 2.6))
                    self.visto = time.time()
                    self.caja = (int((320 - x - w)*.75), int(y*.75), int(w*.75), int(h*.75))
                self.cuadro = mini.tobytes()
                time.sleep(0.03)
        except Exception as ex:
            self.error = f"Cámara no disponible ({type(ex).__name__})"
        finally:
            if cap is not None:
                cap.release()
            self.cuadro = None
            self.activa = False

class Escena:
    """Ojo digital: píxeles, barras y datos corruptos."""
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.c = (W/2, H/2)
        self.r = min(W*.3, H*.42)
        self.p = max(5, int(self.r/20))          # tamaño de píxel
        self.trozos = []
        self.trama = pygame.Surface((W, H)); self.trama.fill((120,120,165))
        for y in range(0, H, 5):
            for x in range(0, W, 5):
                self.trama.fill((255,255,255), (x, y, 4, 4))
        f = pygame.font.SysFont("consolas,couriernew,monospace", 13, bold=True)
        self.textos = [f.render(t, True, c) for t in
                       ("0xC7F1", "CRYONIX", "ERR_404", "01101", "NO SIGNAL", "//watching", "SYNC", "0xFF00FF", "REC")
                       for c in ((120,140,255), (235,245,255))]
        self.ruido = [[random.random() for _ in range(97)] for _ in range(150)]

    blanco = 0.0
    armado = 0.0
    _piezas = None

    def piezas_iris(self):
        """Corta el iris en gajos (dos anillos y un centro). Se calcula una sola vez."""
        if self._piezas is None:
            R2 = int(self.r*.66*1.09)
            self._piezas = []
            anillos = ((0, .5, 6), (.5, 1.0, 12))
            for dentro, fuera, n in anillos:
                for i in range(n):
                    a0, a1 = i*TAU/n, (i+1)*TAU/n
                    pts = ([polar((R2,R2), R2*fuera, a0 + (a1-a0)*k/5) for k in range(6)] +
                           [polar((R2,R2), R2*dentro, a1 - (a1-a0)*k/5) for k in range(6)])
                    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                    caja = pygame.Rect(int(min(xs)), int(min(ys)), int(max(xs)-min(xs))+2, int(max(ys)-min(ys))+2)
                    molde = pygame.Surface(caja.size, pygame.SRCALPHA)
                    local = [(x-caja.x, y-caja.y) for x, y in pts]
                    pygame.draw.polygon(molde, (255,255,255,255), local)
                    orden = len(self._piezas)
                    self._piezas.append((caja, molde, local, (a0+a1)/2, (orden*7 % 18)/18*.4, R(-220,220), R(1.5,2.6)))
            self._R2 = R2
        return self._piezas

    def volar_iris(self, pantalla, imagen, centro):
        piezas, R2 = self.piezas_iris(), self._R2
        for caja, molde, local, ang, retraso, giro, lejos in piezas:
            k = max(0.0, min(1.0, (self.armado - retraso) / .6))
            if k <= 0:
                continue
            falta = (1 - k)**3                      # llegan rápido y frenan al encajar
            trozo = pygame.Surface(caja.size, pygame.SRCALPHA)
            trozo.blit(imagen, (0,0), caja)
            trozo.blit(molde, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
            if k < 1:
                pygame.draw.lines(trozo, (0,255,255) if int(giro) % 2 else (255,30,130), True, local, 2)
            destino = (centro[0] - R2 + caja.centerx, centro[1] - R2 + caja.centery)
            pos = polar(destino, self.r*lejos*falta, ang)
            girado = pygame.transform.rotate(trozo, giro*falta)
            if .02 < falta:                         # estela de color
                estela = girado.copy()
                estela.fill((0,200,255,90), special_flags=pygame.BLEND_RGBA_MULT)
                pantalla.blit(estela, estela.get_rect(center=polar(destino, self.r*lejos*min(1, falta*1.35), ang)))
            pantalla.blit(girado, girado.get_rect(center=pos))


    def dibujar_iris_suelto(self, pantalla, direccion, progreso):
        """Renderiza el iris separado del párpado durante una anomalía breve."""
        fase = max(0.0, min(1.0, progreso))
        viaje = math.sin(math.pi * fase)
        cx, cy = self.c
        x = int(cx + direccion * self.r * (1.28 + 0.16 * viaje))
        y = int(cy - self.r * (0.48 + 0.08 * viaje))
        radio = max(8, int(self.r * 0.19))
        centro = (x, y)
        pygame.draw.circle(pantalla, (0, 245, 255), centro, radio + 5, 3)
        pygame.draw.circle(pantalla, (255, 35, 160), centro, radio + 2, 2)
        pygame.draw.circle(pantalla, (18, 5, 75), centro, radio)
        pygame.draw.circle(pantalla, (105, 45, 235), centro, int(radio * 0.72))
        pygame.draw.circle(pantalla, (5, 0, 25), centro, int(radio * 0.34))
        pygame.draw.circle(
            pantalla, (255, 255, 255),
            (x - int(radio * 0.32), y - int(radio * 0.34)),
            max(2, int(radio * 0.12))
        )

    def estrella(self, sup, c, tam, color):
        pygame.draw.polygon(sup, color, [polar(c, tam if i % 2 == 0 else tam*.18, i*TAU/8) for i in range(8)])

    def dibujar(self, pantalla, mx, my, abre, pupila, quieto, t, dt, audio_level=0.0, hacker_mode=False):
        W, H, r, p = self.W, self.H, self.r, self.p
        cx, cy = self.c
        pantalla.fill((2,0,12))
        azar = random.Random(int(t*6))
        for i in range(90):                      # barras verticales de luz, más densas a la izquierda
            x = int(azar.random()**1.7*W*.8)
            claro = 1 - x/(W*.8)
            color = mezclar((12,0,90), azar.choice(((40,60,255), (150,200,255), (255,255,255))), claro*azar.random())
            pygame.draw.rect(pantalla, color, (x, azar.randrange(-H//3, H), azar.randint(2,16), azar.randint(H//8, H//2)))
        for _ in range(16):                      # racimos de bloques corruptos
            gx, gy = azar.randrange(int(W*.55), W), azar.randrange(H)
            for _ in range(azar.randint(12,45)):
                color = azar.choice(((0,0,0), (255,255,255), (30,255,110), (255,20,70), (40,40,255), (20,20,90)))
                pantalla.fill(color, (gx + azar.randint(-5,5)*7, gy + azar.randint(-9,9)*7, azar.choice((4,7,14)), azar.choice((4,7))))
        for _ in range(9):                       # destellos diagonales
            x = azar.randrange(int(W*.6))
            pygame.draw.polygon(pantalla, (225,240,255), ((x, 0), (x + azar.randint(4,18), 0), (x - azar.randint(30,130), H*azar.uniform(.2,.55))))
        for _ in range(14):
            pantalla.blit(azar.choice(self.textos), (azar.randrange(W), azar.randrange(H)))

        ix, iy = cx + mx*r*.42, cy + my*r*.24      # centro del iris
        reaccion = max(0.0, min(1.0, float(audio_level)))
        expansion = 1.0 + reaccion * 0.10          # el iris se dilata con la música
        ri, rp = r*.66*expansion, r*.66*expansion*pupila
        pantalla.blit(self.trama, (0,0), special_flags=pygame.BLEND_RGB_MULT)   # puntos solo en el fondo
        def borde(signo, alto):
            return [(cx + k*r*1.5, cy + signo*alto*r*(1 - k*k)**.9*abre) for k in (i/40 - 1 for i in range(81))]
        sup, inf = borde(-1, .84), borde(1, .72)
        forma = sup + inf[::-1]
        capa = pygame.Surface((W,H), pygame.SRCALPHA)
        for i in range(24, 0, -1):                       # globo con degradado suave
            k = i/24
            pygame.draw.circle(capa, mezclar((255,255,255), (20,14,120), k**1.6), (cx, cy), r*1.55*k)
        c = (ix, iy)
        halo_colores = ((0, 255, 75), (255, 20, 35)) if hacker_mode else ((0,255,255), (255,20,120))
        for dx, col in ((-r*.022, halo_colores[0]), (r*.022, halo_colores[1])):
            pygame.draw.circle(capa, col, (ix+dx, iy), ri*1.07)
        pygame.draw.circle(capa, (5,0,5) if hacker_mode else (6,0,45), c, ri*1.06)
        if reaccion > 0.015:
            brillo = int(55 + reaccion * 150)
            pygame.draw.circle(capa, (0, 255, 65, brillo) if hacker_mode else (0, 220, 255, brillo), c, int(ri * (1.12 + reaccion * 0.05)), max(2, int(r * 0.018)))
            pygame.draw.circle(capa, (255, 25, 40, int(brillo * 0.72)) if hacker_mode else (205, 65, 255, int(brillo * 0.72)), c, int(ri * 1.19), max(1, int(r * 0.009)))
        tonos = ((18,0,4), (75,0,12), (150,0,20), (225,12,32), (255,95,105)) if hacker_mode else ((14,0,110), (80,20,230), (30,90,255), (60,230,255), (235,255,255))
        for i in range(48, 0, -1):                       # degradado violeta, azul y cian
            k = i/48
            j = min(3.999, (1-k)*4.6)
            pygame.draw.circle(capa, mezclar(tonos[int(j)], tonos[int(j)+1], j % 1), c, ri*k)
        for i, fila in enumerate(self.ruido):            # fibras
            ang = i/len(self.ruido)*TAU + fila[1]*.07
            col = ((255, 45, 55) if fila[3] > .85 else mezclar((65,0,8), (255,115,120), fila[2])) if hacker_mode else ((255,60,190) if fila[3] > .85 else mezclar((20,10,150), (220,255,255), fila[2]))
            pygame.draw.aaline(capa, col, polar(c, rp*1.08, ang), polar(c, ri*(.55 + .42*fila[4]), ang + (fila[5]-.5)*.12))
        anillos_iris = ((.9,.5,5,(255,90,95),.022), (.76,-.8,3,(0,255,70),.03), (.97,-.25,9,(110,0,10),.014)) if hacker_mode else ((.9,.5,5,(255,255,255),.022), (.76,-.8,3,(255,40,150),.03), (.97,-.25,9,(0,255,230),.014))
        for radio, vel, partes, col, g in anillos_iris:
            caja = pygame.Rect(0, 0, ri*radio*2, ri*radio*2); caja.center = c
            for i in range(partes):                      # anillos cortados que giran
                ang = t*vel + i*TAU/partes
                pygame.draw.arc(capa, col, caja, ang, ang + TAU/partes*.55, max(2, int(r*g)))
        pygame.draw.circle(capa, (255,80,90) if hacker_mode else (255,255,255), c, rp + r*.022)
        pygame.draw.circle(capa, (0,255,70) if hacker_mode else (255,30,130), (ix + r*.008, iy), rp + r*.008)
        pygame.draw.circle(capa, (0,0,0), c, rp)
        self.estrella(capa, c, rp*.55*(.85 + .15*math.sin(t*3)), (255,35,45) if hacker_mode else (90,240,255))
        brillo_iris = (255, 210, 210) if hacker_mode else (255,255,255)
        self.estrella(capa, (ix - ri*.36, iy - ri*.4), ri*.34, brillo_iris)
        self.estrella(capa, (ix + ri*.37, iy + ri*.32), ri*.15, brillo_iris)
        pygame.draw.circle(capa, brillo_iris, (ix - ri*.36, iy - ri*.4), ri*.085)
        for i in range(90):                              # puntos de trama en el blanco del ojo
            fila = self.ruido[i % len(self.ruido)]
            x, y = cx + (fila[6]-.5)*r*2.9, cy + (fila[7]-.5)*r*1.4
            if math.hypot(x-ix, y-iy) > ri*1.15:
                pygame.draw.circle(capa, (90,80,230), (x, y), 1 + fila[8]*2.5)
        imagen = None
        if self.blanco > 0:                              # ojo en blanco, con estática y grietas
            self.piezas_iris()
            imagen = pygame.Surface((self._R2*2, self._R2*2), pygame.SRCALPHA)
            imagen.blit(capa, (0,0), (int(ix) - self._R2, int(iy) - self._R2, self._R2*2, self._R2*2))
            velo = pygame.Surface((W,H), pygame.SRCALPHA)
            alfa = int(255*self.blanco)
            velo.fill((236,240,255,alfa))
            for _ in range(70):
                velo.fill((150,160,235,alfa), (cx + R(-1.5,1.5)*r, cy + R(-.85,.75)*r, R(4,50), 2))
            for i in range(9):
                p0, ang = (cx + math.cos(i*TAU/9)*r*1.5, cy + math.sin(i*TAU/9)*r*.8), i*TAU/9 + math.pi
                pts = [p0]
                for j in range(1, 6):
                    pts.append(polar(pts[-1], r*.14, ang + (self.ruido[i][j]-.5)*1.6))
                pygame.draw.lines(velo, (120,110,220,alfa), False, pts, 2)
            capa.blit(velo, (0,0))
        recorte = pygame.Surface((W,H), pygame.SRCALPHA)
        pygame.draw.polygon(recorte, (255,255,255,255), forma)
        capa.blit(recorte, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
        pantalla.blit(capa, (0,0))
        if hacker_mode:
            # El iris ya se dibujó con su paleta roja; solo oscurecemos el blanco original.
            sombra_roja = pygame.Surface((W, H), pygame.SRCALPHA)
            pygame.draw.polygon(sombra_roja, (28, 0, 5, 92), forma)
            # Recorta la sombra para que NO tape el iris ni la pupila.
            mascara_iris = pygame.Surface((W, H), pygame.SRCALPHA)
            pygame.draw.circle(mascara_iris, (255,255,255,255), (int(ix), int(iy)), int(ri * 1.08))
            sombra_roja.blit(mascara_iris, (0,0), special_flags=pygame.BLEND_RGBA_SUB)
            pantalla.blit(sombra_roja, (0,0))
        if imagen is not None and self.armado > 0 and self.blanco > 0:
            self.volar_iris(pantalla, imagen, (ix, iy))
        pygame.draw.lines(pantalla, (0,0,14), True, forma, max(6, int(r*.07)))
        pygame.draw.lines(pantalla, (0, 0, 0) if hacker_mode else (150,190,255), False, sup, max(2, int(r*.012)))
        pygame.draw.lines(pantalla, (185, 0, 20) if hacker_mode else (255,40,110), False, inf, max(2, int(r*.008)))
        pestañas = ((0, 255, 75), (0, 190, 55), (0, 0, 0)) if hacker_mode else ((0,255,255), (255,20,120), (255,255,255))
        for dx, col in ((-r*.02, pestañas[0]), (r*.02, pestañas[1]), (0, pestañas[2])):
            for j in range(6, 75, 4):                    # pestañas curvas con sombra de color
                x, y = sup[j]; k = j/40 - 1
                largo = r*(.14 + .2*self.ruido[j][0])*(1.3 if j % 8 == 2 else 1)
                medio = (x + dx + k*largo*.6, y - largo*.65*(.4 + .6*abre))
                punta = (x + dx + k*largo*1.5, y - largo*.85*(.4 + .6*abre))
                pygame.draw.polygon(pantalla, col, ((x+dx - r*.02, y), medio, punta, (x+dx + r*.02, y)))
        for j in range(10, 72, 7):                       # rímel chorreado tipo señal corrupta
            x, y = inf[j]
            largo = r*(.08 + .3*self.ruido[j][1])*(.8 + .2*math.sin(t*2 + j))
            for q in range(int(largo/6)):
                col = mezclar((120,200,255), (30,0,120), q*6/largo)
                pantalla.fill(col, (x + (self.ruido[j][q % 9]-.5)*5, y + r*.04 + q*6, max(2, 9 - q//2), 5))
        for i in range(16):                              # destellos y cruces alrededor
            fila = self.ruido[i+20]
            x, y = fila[0]*W, fila[1]*H
            if math.hypot((x-cx)/1.7, y-cy) > r:
                tam = r*(.025 + .055*fila[2])*(.6 + .4*math.sin(t*4 + i))
                if i % 3:
                    self.estrella(pantalla, (x, y), tam, (255,255,255) if i % 2 else (90,240,255))
                else:
                    for sx in (-1, 1):
                        pygame.draw.line(pantalla, (255,50,150), (x - tam*.6, y - sx*tam*.6), (x + tam*.6, y + sx*tam*.6), 3)
        if abre < .5:
            pygame.draw.rect(pantalla, (210,240,255), (cx - r*1.5, cy - 1, r*3, 3))

        for q in self.trozos:
            q[0] += q[2]*dt; q[1] += q[3]*dt; q[4] -= dt
            pantalla.fill(q[5], (q[0]//p*p, q[1]//p*p, p*2, p))
        self.trozos = [q for q in self.trozos if q[4] > 0]
        chico = pygame.transform.smoothscale(pantalla, (W//8, H//8))    # resplandor
        chico.fill((120,130,185), special_flags=pygame.BLEND_RGB_MULT)
        pantalla.blit(pygame.transform.smoothscale(chico, (W,H)), (0,0), special_flags=pygame.BLEND_RGB_ADD)

    def romper(self):
        for _ in range(60):
            self.trozos.append([self.c[0] + R(-1.4,1.4)*self.r, self.c[1], R(-420,420), R(-60,60), R(.15,.5),
                                random.choice(((90,245,255), (255,60,210), (160,80,255)))])

def vista_previa(pantalla, cam, fuente):
    datos, caja = cam.cuadro, cam.caja
    if not datos:
        return
    img = pygame.image.frombuffer(datos, (240,180), "RGB").copy()
    img.fill((205,150,255), special_flags=pygame.BLEND_RGB_MULT)
    if caja:
        x, y, w, h = caja; l = w//4
        for cx, cy, sx, sy in ((x,y,1,1), (x+w,y,-1,1), (x,y+h,1,-1), (x+w,y+h,-1,-1)):
            pygame.draw.lines(img, (240,220,255), False, [(cx+sx*l,cy), (cx,cy), (cx,cy+sy*l)], 2)
    r = img.get_rect(topright=(pantalla.get_width()-16, 34))
    pantalla.blit(img, r)
    pygame.draw.rect(pantalla, (140,60,220), r.inflate(4,4), 2)
    pantalla.blit(fuente.render("TU CÁMARA  (V oculta)", True, (217,194,255)), (r.x, 12))

def cursor_global():
    """Posición del cursor respecto a la ventana, aunque esté fuera de ella (Windows)."""
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes
        punto = wintypes.POINT()
        ventana = wintypes.HWND(pygame.display.get_wm_info()["window"])
        u32 = ctypes.windll.user32
        if u32.GetCursorPos(ctypes.byref(punto)) and u32.ScreenToClient(ventana, ctypes.byref(punto)):
            return punto.x, punto.y
    return pygame.mouse.get_pos()

def glitch(pantalla, fuerza):
    """fuerza 0..1: separación de color, líneas, franjas rotas y bloques corruptos."""
    W, H = pantalla.get_size()
    d = int(2 + 14*fuerza)
    rojo, cian = pantalla.copy(), pantalla.copy()
    rojo.fill((255,0,0), special_flags=pygame.BLEND_RGB_MULT)
    cian.fill((0,255,255), special_flags=pygame.BLEND_RGB_MULT)
    pantalla.fill((0,0,0))
    pantalla.blit(rojo, (-d, 0))
    pantalla.blit(cian, (d, 0), special_flags=pygame.BLEND_RGB_ADD)
    copia = pantalla.copy()
    for _ in range(int(2 + 26*fuerza)):          # franjas desplazadas
        y, h = random.randrange(H), random.randint(2, int(6 + 30*fuerza))
        dx = int(R(-1,1)*(8 + 110*fuerza))
        pantalla.blit(copia, (dx, y), (0, y, W, h))
    for _ in range(int(14*fuerza**2)):           # bloques copiados fuera de sitio
        w, h = random.randint(30,170), random.randint(8,40)
        origen = (random.randrange(W), random.randrange(H), w, h)
        pantalla.blit(copia, (random.randrange(W), random.randrange(H)), origen)
    for _ in range(int(4 + 30*fuerza)):
        color = random.choice(((0,255,255), (255,40,200), (170,90,255)))
        pygame.draw.rect(pantalla, color, (random.randrange(W), random.randrange(H), random.randint(4,90), random.randint(1,3)))
    sombra = (150,150,165)
    for y in range(0, H, 3):                     # líneas de monitor
        pantalla.fill(sombra, (0, y, W, 1), special_flags=pygame.BLEND_RGB_MULT)

class Caos:
    """Lag, restos de cuadros anteriores y roturas."""
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.anterior = None
        self.lag_hasta = self.ini = 0
        ahora = time.time()
        self.prox_lag, self.prox_rotura = ahora + 3, ahora + 6
        cx, cy, r = W/2, H/2, min(W*.3, H*.42)
        angs = [i/11*TAU + R(-.2,.2) for i in range(11)]
        aros = [[(cx, cy)]*11] + [[polar((cx, cy), r*k*R(.75,1.25), a) for a in angs] for k in (.45, 1.0)]
        aros.append([polar((cx, cy), r*1.9, a) for a in angs])
        self.piezas = []
        for n in range(3):
            for i in range(11):
                j = (i+1) % 11
                pts = [aros[n][i], aros[n+1][i], aros[n+1][j], aros[n][j]]
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                caja = pygame.Rect(min(xs), min(ys), max(xs)-min(xs)+2, max(ys)-min(ys)+2).clip((0,0,W,H))
                if caja.w < 2 or caja.h < 2:
                    continue
                local = [(x-caja.x, y-caja.y) for x, y in pts]
                molde = pygame.Surface(caja.size, pygame.SRCALPHA)
                pygame.draw.polygon(molde, (255,255,255,255), local)
                mx, my = sum(xs)/4 - cx, sum(ys)/4 - cy
                largo = math.hypot(mx, my) or 1
                self.piezas.append((caja, molde, local, pts, (mx/largo, my/largo), R(.08,.35)*r))

    def romper(self, ahora):
        self.ini = ahora

    def blanco(self, ahora):
        """0 = iris normal, 1 = ojo en blanco (se va cuando el iris ya se armó)."""
        seg = ahora - self.ini
        return max(0.0, min(1.0, (seg - .4)*3.5, (3.2 - seg)*3.5))

    def armado(self, ahora):
        """0 = los pedazos del iris aún no llegan, 1 = iris completo."""
        return max(0.0, min(1.0, (ahora - self.ini - 1.25) / 1.65))

    def rotura(self, pantalla, ahora):
        if ahora > self.prox_rotura:
            self.romper(ahora); self.prox_rotura = ahora + R(8, 14)
        f = (ahora - self.ini) / 2.4
        if not 0 <= f < 1:
            return
        fuerza = min(1, f*7) * (1 if f < .45 else max(0, (1-f)/.55))**2   # estalla, flota y se rearma
        copia = pantalla.copy()
        for caja, molde, local, pts, _, _ in self.piezas:
            pygame.draw.polygon(pantalla, (0,0,10), pts)
        for caja, molde, local, pts, (dx, dy), dist in self.piezas:
            trozo = pygame.Surface(caja.size, pygame.SRCALPHA)
            trozo.blit(copia, (0,0), caja)
            trozo.blit(molde, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
            pygame.draw.lines(trozo, random.choice(((0,255,255), (255,30,110), (255,255,255))), True, local, 2)
            salto = R(-6,6)*fuerza
            pantalla.blit(trozo, (caja.x + dx*dist*fuerza + salto, caja.y + dy*dist*fuerza + dist*.3*fuerza*fuerza))

    def lag(self, pantalla, ahora):
        if self.anterior and ahora < self.lag_hasta:          # imagen congelada a tirones
            pantalla.blit(self.anterior, (0,0))
            for _ in range(3):
                y = random.randrange(self.H)
                pantalla.blit(self.anterior, (random.randint(-40,40), y), (0, y, self.W, random.randint(8,50)))
            return
        if ahora > self.prox_lag and ahora - self.ini > 3.2:
            self.lag_hasta = ahora + R(.12, .45)
            self.prox_lag = ahora + R(2, 5)
        if self.anterior:                                     # bloques que se quedan pegados
            activo = ahora - self.ini < 3.2
            for _ in range(26 if activo else 4):
                w, h = random.randrange(2,12)*12, random.randrange(1,5)*12
                x, y = random.randrange(self.W)//12*12, random.randrange(self.H)//12*12
                pantalla.blit(self.anterior, (x + random.randint(-24,24), y), (x, y, w, h))
        self.anterior = pantalla.copy()



def dibujar_marco_hitboxes(pantalla):
    W, _ = pantalla.get_size()
    x = W - 126
    return {
        "min": pygame.Rect(x, 0, 42, 34),
        "max": pygame.Rect(x+42, 0, 42, 34),
        "close": pygame.Rect(x+84, 0, 42, 34),
    }, pygame.Rect(0, 0, max(0, W-126), 34)

def dibujar_marco_cryonix(pantalla, ahora):
    """Barra de título y controles propios, con micro-glitches decorativos."""
    W, _ = pantalla.get_size()
    alto = 34
    barra = pygame.Surface((W, alto), pygame.SRCALPHA)
    pygame.draw.rect(barra, (9, 5, 24, 242), (0, 0, W, alto))
    pygame.draw.line(barra, (145, 65, 225, 210), (0, alto-1), (W, alto-1), 1)
    pygame.draw.line(barra, (0, 225, 255, 100), (0, 1), (W, 1), 1)
    fuente = pygame.font.SysFont("consolas,monospace", 13, bold=True)
    marca = fuente.render("◈  CRYONIX  //  TEST BUILD", True, (220, 195, 255))
    barra.blit(marca, (12, 10))
    # Pequeñas interferencias que recorren la barra de vez en cuando.
    if int(ahora * 7) % 13 == 0:
        gx = int((ahora * 173) % max(1, W-90))
        pygame.draw.rect(barra, (0, 235, 255, 150), (gx, 5, 18, 2))
        pygame.draw.rect(barra, (255, 35, 160, 150), (gx+5, 27, 12, 2))
    botones = {}
    x = W - 3*42
    for nombre, rect in zip(("min", "max", "close"),
                            (pygame.Rect(x, 0, 42, alto),
                             pygame.Rect(x+42, 0, 42, alto),
                             pygame.Rect(x+84, 0, 42, alto))):
        botones[nombre] = rect
        hover = rect.collidepoint(pygame.mouse.get_pos())
        if hover:
            color = (100, 45, 145, 230) if nombre != "close" else (190, 35, 85, 235)
            pygame.draw.rect(barra, color, (rect.x, 2, rect.w, alto-4), border_radius=5)
        cx, cy = rect.center
        col = (240, 225, 255) if not hover else (255, 255, 255)
        if nombre == "min":
            pygame.draw.line(barra, col, (cx-6, cy+4), (cx+6, cy+4), 2)
        elif nombre == "max":
            pygame.draw.rect(barra, col, (cx-6, cy-6, 12, 12), 2, border_radius=1)
        else:
            pygame.draw.line(barra, col, (cx-5, cy-5), (cx+5, cy+5), 2)
            pygame.draw.line(barra, col, (cx+5, cy-5), (cx-5, cy+5), 2)
    pantalla.blit(barra, (0, 0))
    return botones, pygame.Rect(0, 0, max(0, W-126), alto)

def dibujar_hacker_theme(surface, ahora):
    """Glitches verdes de fondo; no dibuja ni sustituye el ojo original."""
    w, h = surface.get_size()
    capa = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(0, h, 5):
        pygame.draw.line(capa, (0, 255, 70, 20), (0, y), (w, y), 1)
    rng = random.Random(int(ahora * 17))
    for _ in range(5):
        y = rng.randrange(h)
        alto = rng.randint(2, 8)
        x = rng.randrange(max(1, w // 3))
        ancho = rng.randint(max(20, w // 6), max(21, w // 2))
        pygame.draw.rect(capa, (0, 255, 65, rng.randint(30, 75)), (x, y, ancho, alto))
    surface.blit(capa, (0, 0))


def dibujar_hacker_overlay(surface, hacker, fuente, ahora):
    """HUD del Hacker Mode con estética verde/negra."""
    if not hacker.active:
        return
    w, h = surface.get_size()
    panel = pygame.Rect(14, h - 112, min(410, w - 28), 92)
    capa = pygame.Surface(panel.size, pygame.SRCALPHA)
    pygame.draw.rect(capa, (0, 8, 2, 238), capa.get_rect(), border_radius=4)
    pygame.draw.rect(capa, (0, 255, 65, 255), capa.get_rect(), 2, border_radius=4)
    pygame.draw.line(capa, (255, 25, 45, 235), (10, 27), (panel.w - 10, 27), 1)
    title = fuente.render("CRYONIX // HOSTILE TAKEOVER", True, (0, 255, 75))
    capa.blit(title, (11, 7))
    remaining = max(0, int(hacker.remaining(ahora)))
    timer = f"SESSION {remaining//3600:02d}:{(remaining%3600)//60:02d}:{remaining%60:02d}"
    capa.blit(fuente.render(timer, True, (255, 45, 55)), (11, 34))
    capa.blit(fuente.render(hacker.message[:45], True, (205, 255, 210)), (11, 61))
    surface.blit(capa, panel.topleft)


def main():
    pygame.init()
    tam = (1100, 700)
    pantalla = pygame.display.set_mode(tam, pygame.NOFRAME)
    pygame.display.set_caption("Cryonix // TEST BUILD")
    ojo, cam, reloj = Escena(*tam), Camara(), pygame.time.Clock()
    ui = pygame.font.SysFont("consolas,monospace", 18)
    dialogos = Dialogos()
    historias = StoryTeller()

    # Sistemas externos: el ojo sigue siendo el motor visual principal.
    test_data = Path.home() / ".cryonix_test"
    ajustes = SettingsManager(test_data / "settings.json")
    voz = VoiceEngine(enabled=ajustes.get("voice_enabled", False))
    sonidos_tema = ThemeSoundscape(enabled=True, volume=0.18)
    ultimo_hablado = ""
    spotify = SpotifyMonitor(enabled=ajustes.get("spotify_enabled", True))
    music_font = pygame.font.SysFont("consolas,monospace", 12, bold=True)
    compact = bool(ajustes.get("compact_mode", False))
    window_modes = WindowModes()
    notification_overlay = NotificationOverlay()
    # El micrófono permanece apagado hasta que el usuario active el asistente.
    assistant_core = DesktopAssistant(spotify_provider=spotify.snapshot)
    assistant_runtime = AssistantRuntime(assistant_core)
    assistant_listener = VoiceListener(lambda command: assistant_runtime.submit(command, tema_nombre))
    assistant_voice_active = False
    assistant_reply_text = ""
    assistant_reply_until = 0.0
    if compact:
        pygame.display.set_mode((380, 300), pygame.NOFRAME)
        ojo = Escena(380, 300)
        window_modes.refresh_window_handle()
        window_modes.place_compact()
    print("[Cryonix Assistant] Atajos: " + window_modes.hotkey_status)
    if ajustes.get("compact_pinned", False) and compact:
        window_modes.set_pinned(True)
    if ajustes.get("compact_clickthrough", False) and compact:
        window_modes.set_clickthrough(True)
    memoria = MemoryManager(test_data / "memory.json")
    dialogos.memory = memoria
    dialogos.dictionary.memory = memoria
    hostile = HostileTakeover(test_data / "hostile_state.json")
    hacker = HackerMode()
    ambient = AmbientBehavior()
    app_pranks = AppPranks()
    prox_app_prank = time.time() + random.uniform(35, 65)
    prox_level4_reminder = time.time() + 600
    ultimo_nivel_travesura = int(ajustes.get('mischief_level', 1))
    hacker_font = pygame.font.SysFont("consolas,monospace", 13, bold=True)
    personalidad = PersonalityEngine()
    reacciones = ReactionManager(memoria)
    reacciones.dictionary = dialogos.dictionary
    comportamientos = BehaviorManager(
        level=ajustes.get("mischief_level", 1),        frequency=ajustes.get("glitch_frequency", 1.0),
        enabled=ajustes.get("unexpected_behaviors", True),
        memory=memoria,
        enabled_events={
            event_id: ajustes.get("event_" + event_id, True)
            for event_id in ("frame_skip", "iris_escape", "expression_desync", "temporal_desync", "stare")
        },
    )
    menu = TestSettingsMenu(ajustes, comportamientos)
    nivel = int(ajustes.get("visual_glitch_level", 1))
    glitches = GlitchManager()
    aviso_travesura, aviso_hasta = "", 0.0
    hostile_prank_until = 0.0
    preguntar, completa, ver = not ajustes.get("camera_enabled", False), False, True
    if not preguntar:
        cam.encender()
    caos = Caos(*tam)
    vigilia = TemaVigilia()
    angel = TemaAngel()
    temas_extra = {"relojero": TemaRelojero(), "glitch": TemaGlitch()}
    tema_nombre = ajustes.get("eye_theme", "vigilia")
    dialogos.tema = tema_nombre
    tema_activo = tema_nombre != "original"
    antes = time.time()
    ultimo_msg, desde = '', 0
    mx = my = 0.0
    pupila, quieto, roto = .4, 0.0, False
    ultimo = (0, 0)
    sx = sy = 0.0                    # pequeños saltos de la mirada
    ahora = time.time()
    parpadeos, prox_parpadeo = [], ahora + 2
    prox_salto, prox_fondo, prox_glitch, fin_glitch = ahora, ahora, ahora + 4, 0
    # Notificaciones independientes: se activan al dejar de mirar/minimizar Cryonix.
    fuera_de_foco_anterior = False
    notificacion_siguiente = ahora + 3.0
    notificacion_forzada_hasta = 0.0

    while True:
        if window_modes.poll_global_hotkey() and compact:
            activo = not window_modes.clickthrough
            if window_modes.set_clickthrough(activo):
                ajustes.set("compact_clickthrough", activo)
                aviso_travesura = "CLICK-THROUGH ACTIVADO" if activo else "CLICK-THROUGH DESACTIVADO"
                aviso_hasta = time.time() + 2.5
        assistant_hotkey = window_modes.poll_assistant_hotkeys()
        if assistant_hotkey == "toggle":
            if assistant_voice_active:
                assistant_listener.stop()
                assistant_voice_active = False
                assistant_reply_text = ""
                assistant_reply_until = 0.0
                aviso_travesura = "ASISTENTE // MICRÓFONO DESACTIVADO"
                notification_overlay.show("MICRÓFONO DESACTIVADO // CRYONIX VUELVE A HABLAR", 3.5)
            else:
                # Primero corta cualquier voz y diálogo: no debe hablar mientras
                # el micrófono calibra ni competir con lo que el usuario diga.
                voz.stop()
                dialogos.ultima = ""
                dialogos.hasta = 0.0
                dialogos.es_historia = False
                ultimo_hablado = ""
                assistant_reply_text = ""
                assistant_reply_until = 0.0
                notification_overlay.hide()
                if assistant_listener.start():
                    assistant_voice_active = True
                    if not ajustes.get("voice_enabled", False):
                        ajustes.set("voice_enabled", True)
                        threading.Thread(target=voz.set_enabled, args=(True,), daemon=True).start()
                    aviso_travesura = "MICRÓFONO ACTIVADO // TE ESCUCHO"
                    notification_overlay.show("MICRÓFONO ACTIVADO // DI «CRYONIX» Y TE ESCUCHO", 5.0)
                else:
                    aviso_travesura = "ASISTENTE // NO SE PUDO INICIAR EL MICRÓFONO"
                    notification_overlay.show("NO SE PUDO ACTIVAR EL MICRÓFONO", 4.0)
                    if assistant_listener.error:
                        print("[Cryonix Assistant] " + assistant_listener.error)
            aviso_hasta = time.time() + 4.0
            notificacion_forzada_hasta = time.time() + 5.0
        elif assistant_hotkey == "push_to_talk":
            if assistant_voice_active:
                assistant_listener.request_push_to_talk()
                aviso_travesura = "ASISTENTE // TE ESCUCHO, HABLA AHORA"
                notification_overlay.show("TE ESCUCHO // HABLA AHORA", 3.0)
            else:
                aviso_travesura = "ASISTENTE // ACTÍVALO CON CTRL+ALT+ESPACIO"
            aviso_hasta = time.time() + 3.0
            notificacion_forzada_hasta = time.time() + 3.5
        assistant_result = assistant_runtime.poll()
        if assistant_result:
            dialogos.ultima = assistant_result.text
            dialogos._idioma_procesado = None
            assistant_reply_text = assistant_result.text
            assistant_reply_until = time.time() + 12.0
            dialogos.hasta = assistant_reply_until
            dialogos.siguiente = time.time() + 14.0
            dialogos.es_historia = False
            ultimo_hablado = ""
            memoria.record_event("assistant_" + str((assistant_result.data or {}).get("intent", "response")))
            memoria.record_dialogue(assistant_result.text)
        ahora = time.time()
        spotify_state = spotify.snapshot()
        dt, antes = min(.1, ahora - antes), ahora
        tiempo_comportamiento = time.monotonic()
        personalidad.update(dt, idle=quieto > 0.7)
        evento, _ = comportamientos.update(tiempo_comportamiento)
        evento_ambiental = ambient.update(tiempo_comportamiento, focused=window_modes.is_focused())
        if evento_ambiental and ajustes.get("dialogues_enabled", True) and not assistant_voice_active:
            tipo_ambiental, dato_ambiental = evento_ambiental
            dialogos.ultima = dialogos.generar("gaze" if tipo_ambiental == "look_away" else tipo_ambiental)
            dialogos.hasta = ahora + 4.5
            dialogos.siguiente = ahora + random.uniform(12, 20)
            memoria.record_event("ambient_" + tipo_ambiental)
            memoria.record_dialogue(dialogos.ultima)
        nivel_actual = int(ajustes.get('mischief_level', 1))
        if nivel_actual >= 4 and ultimo_nivel_travesura < 4:
            aviso_travesura = 'ABSOLUTE CHAOS // PUEDE ABRIR/CERRAR APPS Y PERDER TRABAJO SIN GUARDAR'
            aviso_hasta = ahora + 8.0
            prox_level4_reminder = ahora + 600
        if nivel_actual < 4:
            prox_level4_reminder = ahora + 600
        elif ahora >= prox_level4_reminder:
            aviso_travesura = 'RECORDATORIO NIVEL 4 // PUEDEN CERRARSE APPS Y PERDERSE CAMBIOS SIN GUARDAR'
            aviso_hasta = ahora + 7.0
            prox_level4_reminder = ahora + 600
        ultimo_nivel_travesura = nivel_actual
        if (nivel_actual >= 4 or hacker.active) and ahora >= prox_app_prank:
            if app_pranks.execute_random():
                aviso_travesura = 'APP PRANK // ' + app_pranks.last_result
                aviso_hasta = ahora + 4.5
                if ajustes.get('dialogues_enabled', True):
                    dialogos.ultima = dialogos.generar("app_prank")
                    dialogos.hasta = ahora + 4.5
            prox_app_prank = ahora + (random.uniform(22, 38) if hacker.active else random.uniform(45, 85))
        if evento and evento != glitches.event_id:
            duracion = max(0.1, comportamientos.active_until - tiempo_comportamiento)
            if evento == "frame_skip" and nivel_actual >= 4 and not hacker.active and hacker.roll(tiempo_comportamiento):
                aviso_travesura = "FRAME SKIP // ANOMALÍA: HOSTILE TAKEOVER ACTIVADO"
                aviso_hasta = ahora + 5.0
                dialogos.ultima = "Oh. Ese fotograma abrió algo que no debía. Qué interesante."
                dialogos.hasta = ahora + 5.0
            glitches.start(evento, tiempo_comportamiento, duracion)
            personalidad.react_to_glitch()
            if ajustes.get('dialogues_enabled', True):
                dialogos.ultima = dialogos.generar(evento)
                dialogos.hasta = ahora + 4.8
                dialogos.siguiente = ahora + random.uniform(15, 22)
        glitches.update(tiempo_comportamiento)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                if hostile.handle_close_attempt():
                    assistant_listener.close(); cam.apagar(); notification_overlay.close(); window_modes.close(); pygame.quit(); return
                hostile_prank_until = ahora + 1.2
                aviso_travesura = "NO. TODAVÍA NO."
                aviso_hasta = ahora + 3.0
                dialogos.ultima = "AH, ¿ASÍ QUE INTENTAS DESHACERTE DE MÍ?"
                dialogos.hasta = ahora + 4.8
                continue
            if ev.type == pygame.VIDEORESIZE:
                ojo = Escena(*pygame.display.get_surface().get_size())
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_TAB:
                if compact:
                    aviso_travesura = "F7 PARA SALIR DEL MODO COMPACTO Y ABRIR AJUSTES"
                    aviso_hasta = ahora + 2.8
                else:
                    menu.toggle()
                continue
            if menu.open:
                action = menu.handle_event(ev)
                if action and action[0] == "theme":
                    tema_nombre = action[1]
                    dialogos.tema = tema_nombre
                    tema_activo = tema_nombre != "original"
                    aviso_travesura = "TEMA // " + tema_nombre.upper()
                    aviso_hasta = ahora + 2.5
                elif action and action[0] == "camera":
                    preguntar = False
                    if action[1]:
                        cam.encender()
                    else:
                        cam.apagar()
                elif action and action[0] == "spotify":
                    spotify.set_enabled(action[1])
                    aviso_travesura = "SPOTIFY // DETECCIÓN ACTIVADA" if action[1] else "SPOTIFY // DETECCIÓN PAUSADA"
                    aviso_hasta = ahora + 2.5
                elif action and action[0] == "trigger_event":
                    event_id = action[1]
                    from behavior.behavior_manager import EVENTS
                    duration = max(1.8, float(EVENTS.get(event_id, {}).get("duration", 1.8)))
                    comportamientos.active_event = event_id
                    comportamientos.active_until = tiempo_comportamiento + duration
                    comportamientos.last_event_at[event_id] = tiempo_comportamiento
                    glitches.start(event_id, tiempo_comportamiento, duration)
                    if event_id == "frame_skip" and int(ajustes.get("mischief_level", 1)) >= 4 and not hacker.active and hacker.roll(tiempo_comportamiento):
                        aviso_travesura = "FRAME SKIP MANUAL // HOSTILE TAKEOVER ACTIVADO"
                        aviso_hasta = ahora + 5.0
                        dialogos.ultima = "¿PROBASTE EL FRAME SKIP? JA. MALA SUERTE."
                        dialogos.hasta = ahora + 5.0
                    personalidad.react_to_glitch()
                    if ajustes.get("dialogues_enabled", True):
                        dialogos.ultima = dialogos.generar(event_id)
                        dialogos.hasta = ahora + 4.8
                    aviso_travesura = f"TEST LAB // {event_id.upper()}"
                    aviso_hasta = ahora + 2.2
                elif action and action[0] == "app_prank_test":
                    if app_pranks.execute_random():
                        aviso_travesura = "PRUEBA APP PRANK // " + app_pranks.last_result
                    else:
                        aviso_travesura = "APP PRANK // " + app_pranks.last_result
                    aviso_hasta = ahora + 5.0
                elif action and action[0] == "level4_warning":
                    aviso_travesura = "ABSOLUTE CHAOS // PUEDE INTERRUMPIR/CERRAR APPS Y PERDER CAMBIOS SIN GUARDAR"
                    aviso_hasta = ahora + 8.0
                elif action and action[0] == "test_hacker":
                    # La prueba simula un Frame Skip, pero respeta ambos requisitos:
                    # nivel 4 y probabilidad real del 30%.
                    if int(ajustes.get("mischief_level", 1)) < 4:
                        aviso_travesura = "HACKER MODE // REQUIERE NIVEL DE TRAVESURA 4"
                    elif hacker.active:
                        aviso_travesura = "HACKER MODE // YA ESTÁ ACTIVO"
                    elif hacker.roll(tiempo_comportamiento):
                        aviso_travesura = "HACKER MODE // FRAME SKIP + NIVEL 4 // ACTIVADO"
                        dialogos.ultima = "ACCESO CONCEDIDO. TRANQUILO, SOLO ESTOY MOLESTANDO."
                        dialogos.hasta = ahora + 5.0
                    else:
                        aviso_travesura = "HACKER MODE // FRAME SKIP DETECTADO, SIN ACTIVACIÓN"
                    aviso_hasta = ahora + 4.5
                elif action and action[0] == "stop_hacker":
                    hacker.stop()
                    aviso_travesura = "HOSTILE TAKEOVER // DETENIDO POR EL USUARIO"
                    aviso_hasta = ahora + 3.5
                elif action and action[0] == "ambient_look_test":
                    ambient.force_look(tiempo_comportamiento)
                    aviso_travesura = "AMBIENT BEHAVIOR // MIRADA INDEPENDIENTE"
                    aviso_hasta = ahora + 3.0
                elif action and action[0] == "voice_test":
                    if ajustes.get("voice_enabled", False):
                        voz.speak("Hola. Soy Cryonix. Mi voz está funcionando correctamente.")
                        aviso_travesura = "VOICE TEST // REPRODUCIENDO"
                    else:
                        aviso_travesura = "VOICE TEST // ACTIVA LA VOZ EN SETTINGS"
                    aviso_hasta = ahora + 3.5
                elif action and action[0] == "voice":
                    voz.set_enabled(action[1])
                    ultimo_hablado = ""
                    aviso_travesura = "VOICE // ACTIVADA" if action[1] else "VOICE // DESACTIVADA"
                    aviso_hasta = ahora + 3.0
                elif action and action[0] == "identity_test":
                    dialogos.ultima = "IDENTITY CHECK // ¿CRYONIX? ¿ESE SOY YO?"
                    dialogos.hasta = ahora + 5.0
                    dialogos.siguiente = ahora + 8.0
                    memoria.record_event("identity_confusion")
                    memoria.record_dialogue(dialogos.ultima)
                    aviso_travesura = "IDENTITY GLITCH // IDENTIDAD INESTABLE"
                    aviso_hasta = ahora + 3.0
                elif action and action[0] == "visual_break":
                    caos.romper(ahora)
                    aviso_travesura = "TEST LAB // ROTURA DEL OJO"
                    aviso_hasta = ahora + 2.5
                elif action and action[0] == "glitch_burst":
                    fin_glitch, prox_glitch = ahora + 2.5, ahora + 3.0
                    nivel = 2
                    ajustes.set("visual_glitch_level", 2)
                    aviso_travesura = "TEST LAB // RÁFAGA GLITCH"
                    aviso_hasta = ahora + 2.5
                elif action and action[0] == "test_notification":
                    notification_overlay.show("PRUEBA DE NOTIFICACIÓN // CRYONIX SIGUE AQUÍ", 7.0)
                    notificacion_forzada_hasta = ahora + 7.0
                    aviso_travesura = "TEST LAB // BURBUJA FLOTANTE"
                    aviso_hasta = ahora + 2.0
                elif action and action[0] == "arm_hostile":
                    hostile.arm()
                    hostile.handle_close_attempt()  # Simula el primer intento, sin cerrar la aplicación.
                    hostile_prank_until = ahora + 1.2
                    aviso_travesura = "HOSTILE TAKEOVER // PRIMER INTENTO SIMULADO"
                    aviso_hasta = ahora + 4.0
                    dialogos.ultima = "AH, ¿ASÍ QUE INTENTAS DESHACERTE DE MÍ?"
                    dialogos.hasta = ahora + 4.8
                elif action and action[0] == "apologize":
                    hostile.apologize()
                    dialogos.ultima = "NO LO HAGAS COSTUMBRE."
                    dialogos.hasta = ahora + 4.8
                    aviso_travesura = "TEST LAB // ESTADO HOSTIL RESTABLECIDO"
                    aviso_hasta = ahora + 2.5
                nivel = int(ajustes.get("visual_glitch_level", nivel))
                continue
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_F7:
                    compact = not compact
                    if not compact:
                        window_modes.set_clickthrough(False)
                        window_modes.set_pinned(False)
                        pygame.display.set_mode((1100, 700), pygame.NOFRAME)
                        window_modes.refresh_window_handle()
                        ajustes.set("compact_pinned", False)
                        ajustes.set("compact_clickthrough", False)
                    else:
                        pygame.display.set_mode((380, 300), pygame.NOFRAME)
                        window_modes.refresh_window_handle()
                        window_modes.place_compact()
                        if ajustes.get("compact_pinned", False):
                            window_modes.set_pinned(True)
                    ajustes.set("compact_mode", compact)
                    ojo = Escena(*pygame.display.get_surface().get_size())
                    aviso_travesura = "MODO COMPACTO" if compact else "MODO NORMAL"
                    aviso_hasta = ahora + 2.5
                    continue
                if ev.key == pygame.K_F8 and compact:
                    window_modes.set_pinned(not window_modes.pinned)
                    ajustes.set("compact_pinned", window_modes.pinned)
                    aviso_travesura = "FIJADO SOBRE OTRAS VENTANAS" if window_modes.pinned else "FIJADO DESACTIVADO"
                    aviso_hasta = ahora + 2.5
                    continue
                if ev.key == pygame.K_F9 and compact:
                    activo = not window_modes.clickthrough
                    if window_modes.set_clickthrough(activo):
                        ajustes.set("compact_clickthrough", activo)
                        aviso_travesura = "CLICK-THROUGH ACTIVADO" if activo else "CLICK-THROUGH DESACTIVADO"
                    else:
                        aviso_travesura = "CLICK-THROUGH NO DISPONIBLE"
                    aviso_hasta = ahora + 2.5
                    continue
                if ev.key == pygame.K_ESCAPE:
                    if hostile.handle_close_attempt():
                        cam.apagar(); notification_overlay.close(); window_modes.close(); pygame.quit(); return
                    hostile_prank_until = ahora + 1.2
                    aviso_travesura = "NO. TODAVÍA NO."
                    aviso_hasta = ahora + 3.0
                    dialogos.ultima = "NO HE TERMINADO CONTIGO."
                    dialogos.hasta = ahora + 4.8
                if preguntar and ev.key in (pygame.K_s, pygame.K_n):
                    preguntar = False
                    if ev.key == pygame.K_s:
                        cam.encender()
                        ajustes.set("camera_enabled", True)
                    else:
                        ajustes.set("camera_enabled", False)
                elif ev.key == pygame.K_c:
                    preguntar = False
                    if cam.activa:
                        cam.apagar()
                        ajustes.set("camera_enabled", False)
                    else:
                        cam.encender()
                        ajustes.set("camera_enabled", True)
                elif ev.key == pygame.K_t:
                    orden_temas = ("original", "vigilia", "angel", "relojero", "glitch")
                    tema_nombre = orden_temas[(orden_temas.index(tema_nombre) + 1) % len(orden_temas)] if tema_nombre in orden_temas else "original"
                    tema_activo = tema_nombre != "original"
                    ajustes.set("eye_theme", tema_nombre)
                    dialogos.tema = tema_nombre
                    aviso_travesura = "TEMA // " + tema_nombre.upper()
                    aviso_hasta = ahora + 2.5
                elif ev.key == pygame.K_x and tema_activo:
                    if tema_nombre == "angel":
                        angel.despertar(ahora)
                    elif tema_nombre == "vigilia":
                        vigilia.despertar(ahora)
                    elif tema_nombre in temas_extra:
                        temas_extra[tema_nombre].despertar(ahora)
                elif ev.key == pygame.K_r:
                    caos.romper(ahora)
                elif ev.key == pygame.K_g:
                    nivel = (nivel + 1) % 3
                    ajustes.set("visual_glitch_level", nivel)
                elif ev.key == pygame.K_m:
                    nuevo_nivel = (comportamientos.level + 1) % 5
                    comportamientos.set_level(nuevo_nivel)
                    ajustes.set("mischief_level", nuevo_nivel)
                    aviso_travesura = f"NIVEL DE TRAVESURA: {nuevo_nivel}/4"
                    aviso_hasta = ahora + 2.5
                elif ev.key == pygame.K_v:
                    ver = not ver
                elif ev.key == pygame.K_SPACE:
                    parpadeos.append(ahora)
                elif ev.key == pygame.K_f:
                    # Entra usando el tamaño de escritorio del monitor actual.
                    # Pygame resuelve (0, 0) a la resolución nativa disponible.
                    if not completa:
                        # Limita la resolución de render para evitar el coste de 4K.
                        # No usamos pygame.SCALED: en algunos equipos falla al crear
                        # el renderer. FULLSCREEN normal cambia al modo de vídeo elegido.
                        info = pygame.display.Info()
                        monitor_w = max(1, int(info.current_w or 1920))
                        monitor_h = max(1, int(info.current_h or 1080))
                        factor = min(1.0, 1920 / monitor_w, 1080 / monitor_h)
                        render_w = max(1, int(monitor_w * factor))
                        render_h = max(1, int(monitor_h * factor))
                        try:
                            pantalla = pygame.display.set_mode(
                                (render_w, render_h),
                                pygame.FULLSCREEN
                            )
                        except pygame.error:
                            # Respaldo para drivers que no aceptan el modo reducido.
                            pantalla = pygame.display.set_mode(
                                (0, 0),
                                pygame.FULLSCREEN
                            )
                        completa = True
                    else:
                        # Recupera el tamaño de ventana anterior según el modo activo.
                        tam_restaurado = (380, 300) if compact else (1100, 700)
                        pantalla = pygame.display.set_mode(tam_restaurado, pygame.NOFRAME)
                        completa = False
                    window_modes.refresh_window_handle()
                    if compact and not completa:
                        window_modes.place_compact()
                    # Las coordenadas de dibujo usan el tamaño lógico de renderizado.
                    Wn, Hn = pantalla.get_size()
                    ojo = Escena(Wn, Hn)
                    caos = Caos(Wn, Hn)
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if ev.button == 1 and compact and not window_modes.clickthrough:
                    # Asa discreta superior: arrastrar la mascota sin cubrir el ojo.
                    Wm = pygame.display.get_surface().get_width()
                    asa = pygame.Rect(Wm//2-34, 2, 68, 18)
                    if asa.collidepoint(ev.pos):
                        window_modes.begin_drag()
                        continue
                    if preguntar:
                        aceptar = pygame.Rect(12, pygame.display.get_surface().get_height()-34, 28, 24)
                        rechazar = pygame.Rect(46, pygame.display.get_surface().get_height()-34, 28, 24)
                        if aceptar.collidepoint(ev.pos):
                            preguntar = False
                            cam.encender()
                            ajustes.set("camera_enabled", True)
                            continue
                        if rechazar.collidepoint(ev.pos):
                            preguntar = False
                            ajustes.set("camera_enabled", False)
                            continue
                if ev.button == 1 and not compact and not window_modes.clickthrough and ev.pos[1] < 34:
                    controles, zona_titulo = dibujar_marco_hitboxes(pygame.display.get_surface())
                    if controles["close"].collidepoint(ev.pos):
                        if hostile.handle_close_attempt():
                            cam.apagar(); notification_overlay.close(); window_modes.close(); pygame.quit(); return
                        hostile_prank_until = ahora + 1.2
                        aviso_travesura = "NO. TODAVÍA NO."
                        aviso_hasta = ahora + 3.0
                        dialogos.ultima = "NO HE TERMINADO CONTIGO."
                        dialogos.hasta = ahora + 4.8
                    elif controles["min"].collidepoint(ev.pos):
                        window_modes.minimize()
                    elif controles["max"].collidepoint(ev.pos):
                        window_modes.toggle_maximize()
                    elif zona_titulo.collidepoint(ev.pos):
                        window_modes.begin_drag()
                    continue
                parpadeos.append(ahora)

        pantalla = pygame.display.get_surface()
        W, H = pantalla.get_size()
        if (caos.W, caos.H) != (W, H):
            caos = Caos(W, H)
        if cam.activa and ahora - cam.visto < 1.5:
            ox, oy = cam.pos
        else:
            px, py = cursor_global()
            ox, oy = math.tanh((px - W/2)/(W*.45)), math.tanh((py - H/2)/(H*.45))
        if ahora > prox_salto:
            sx, sy, prox_salto = R(-.07,.07), R(-.07,.07), ahora + R(.4, 1.8)
        ox, oy = ambient.adjust_gaze(ox, oy, tiempo_comportamiento)
        if glitches.event_id == "stare":
            mx += (0.0 - mx)*.18
            my += (0.0 - my)*.18
        else:
            mx += (ox + sx - mx)*.18
            my += (oy + sy - my)*.18

        if ahora > prox_parpadeo:
            parpadeos.append(ahora)
            if random.random() < .2: parpadeos.append(ahora + .3)   # a veces doble
            prox_parpadeo = ahora + R(2, 6)
        abre = 1.0
        for ini in parpadeos:
            f = (ahora - ini) / .24
            if 0 <= f <= 1: abre = min(abre, max(.03, abs(1 - 2*f)**1.5))
        parpadeos = [i for i in parpadeos if ahora - i < .3]
        salto_parpadeo = glitches.blink_override(tiempo_comportamiento)
        if salto_parpadeo is not None:
            abre = salto_parpadeo

        # pupila: se dilata al acercarte (cara) o al llevar el cursor al centro
        if cam.activa and ahora - cam.visto < 1.5 and cam.caja:
            cerca = max(0, min(1, (cam.caja[2] - 40)/80))
        else:
            cerca = max(0, 1 - math.hypot(ox, oy))
        pupila += (.2 + .38*cerca - pupila)*min(1, dt*5)
        # la escarcha crece si te quedas quieto y retrocede si te mueves
        movido = math.hypot(ox - ultimo[0], oy - ultimo[1]) > .03
        ultimo = (ox, oy)
        quieto = max(0, quieto - dt*1.5) if movido else min(1, quieto + dt*.12)
        if abre < .15 and not roto: ojo.romper()
        roto = abre < .15
        ojo.blanco, ojo.armado = caos.blanco(ahora), caos.armado(ahora)
        gx, gy = glitches.pupil_offset(tiempo_comportamiento)
        # La pupila y el halo responden al pico REAL de la sesión de Spotify.
        nivel_spotify = spotify_state.get("audio_level", 0.0) if spotify_state["playing"] else 0.0
        pulso_musical = 0.16 * min(1.0, nivel_spotify * 2.8)
        if tema_nombre == "angel":
            ojo.trozos.clear()
            angel.dibujar(pantalla, limitar(mx + gx), limitar(my + gy), abre, min(.92, pupila + pulso_musical), ahora, nivel_spotify)
        elif tema_nombre in temas_extra:
            ojo.trozos.clear()
            temas_extra[tema_nombre].dibujar(pantalla, limitar(mx + gx), limitar(my + gy), abre, min(.92, pupila + pulso_musical), ahora, nivel_spotify)
        elif tema_nombre == "vigilia":
            ojo.trozos.clear()
            vigilia.dibujar(pantalla, limitar(mx + gx), limitar(my + gy), abre, min(.92, pupila + pulso_musical), ahora, nivel_spotify)
        else:
            ojo.dibujar(pantalla, limitar(mx + gx), limitar(my + gy), abre, min(.92, pupila + pulso_musical), quieto, ahora % 1000, dt, nivel_spotify, hacker.active)
            dibujar_visualizer_spotify(pantalla, ojo, nivel_spotify, ahora / 1000.0)

        if ahora > prox_glitch:                    # ráfagas
            fin_glitch, prox_glitch = ahora + R(.15,.4), ahora + R(1.5, 4)
        rafaga = ahora < fin_glitch
        base, pico = ((.02,.3), (.04,.6), (.2,1.0))[nivel]
        if tema_nombre == "angel" or tema_nombre in temas_extra:
            caos.prox_rotura = ahora + 10
        elif tema_nombre == "vigilia":
            caos.prox_rotura = ahora + 10
            caos.rotura(pantalla, ahora)
            if rafaga:
                glitch(pantalla, pico * .25)
        else:
            caos.rotura(pantalla, ahora)
            glitch(pantalla, pico if rafaga else base)
            caos.lag(pantalla, ahora)
        if glitches.event_id == "iris_escape" and tema_nombre == "original":
            progreso_iris = (tiempo_comportamiento - glitches.started_at) / glitches.duration
            ojo.dibujar_iris_suelto(pantalla, glitches.iris_direction, progreso_iris)

        # Los efectos solo acompañan la animación especial propia del tema.
        if tema_nombre == "angel":
            intensidad_sonora = getattr(angel, "animation_power", 0.0)
        elif tema_nombre == "vigilia":
            intensidad_sonora = getattr(vigilia, "animation_power", 0.0)
        elif tema_nombre in temas_extra:
            intensidad_sonora = getattr(temas_extra[tema_nombre], "animation_power", 0.0)
        elif tema_nombre == "original":
            # ORIGINAL: acompaña la rotura radial del ojo (Caos.rotura),
            # no la fuga independiente del iris ni los eventos de diálogo.
            progreso_rotura = (ahora - caos.ini) / 2.4
            if 0.0 <= progreso_rotura < 1.0:
                intensidad_sonora = min(1.0, progreso_rotura * 7.0) * (
                    1.0 if progreso_rotura < 0.45
                    else max(0.0, (1.0 - progreso_rotura) / 0.55)
                ) ** 2
            else:
                intensidad_sonora = 0.0
        else:
            intensidad_sonora = 0.0
        sonidos_tema.update(tema_nombre, intensidad_sonora, ahora)

        if ver: vista_previa(pantalla, cam, ui)

        if spotify_state["playing"]:
            track = f"♫ SPOTIFY  //  {spotify_state['title']} — {spotify_state['artist']}"
            max_width = max(100, W - 24)
            while music_font.size(track)[0] > max_width and len(track) > 12:
                track = track[:-5] + "…"
            music_label = music_font.render(track, True, (190, 245, 255))
            music_bg = pygame.Surface((music_label.get_width()+18, 25), pygame.SRCALPHA)
            pygame.draw.rect(music_bg, (9, 5, 28, 205), music_bg.get_rect(), border_radius=7)
            pygame.draw.rect(music_bg, (0, 220, 235, 170), music_bg.get_rect(), 1, border_radius=7)
            pantalla.blit(music_bg, (10, 38))
            pantalla.blit(music_label, (19, 44))

        if ahora < aviso_hasta: msg = aviso_travesura
        elif preguntar: msg = "¿Permitir usar tu cámara?  S = sí   N = no (sigo el cursor)"
        elif cam.error: msg = cam.error + ". Sigo tu cursor."
        elif cam.activa: msg = "Te estoy mirando  (C apaga la cámara)" if ahora - cam.visto < 1.5 else "Buscando tu cara... sigo el cursor"
        else: msg = "Sigo tu cursor  (C enciende la cámara)"
        if msg != ultimo_msg: ultimo_msg, desde = msg, ahora
        txt = ui.render(msg, True, (217,194,255), (11,5,18))
        if not compact and (preguntar or ahora - desde < 3):
            pantalla.blit(txt, txt.get_rect(midbottom=(W/2, H-14)))
        # Las burbujas automáticas funcionan tanto en modo normal como compacto.
        # Si Cryonix pierde el foco (otra ventana lo cubre o se minimiza), avisa fuera de su ventana.
        dialogos.tema_angel = tema_nombre == "angel"
        notification_overlay.set_theme(tema_nombre)
        prueba_manual_activa = ahora < notificacion_forzada_hasta
        if prueba_manual_activa:
            fuera_de_foco_anterior = False
        elif ajustes.get("dialogues_enabled", True) and not assistant_voice_active:
            fuera_de_foco = not window_modes.is_focused()
            if fuera_de_foco:
                if not fuera_de_foco_anterior:
                    notificacion_siguiente = ahora + 2.5
                if ahora >= notificacion_siguiente:
                    # No reemplaza una burbuja ni corta una lectura en curso.
                    if not voz.is_busy and not notification_overlay.visible:
                        mensaje = dialogos.language_glitch.apply(dialogos.generar())
                        notification_overlay.show(mensaje, 5.5)
                        if ajustes.get("voice_enabled", False):
                            voz.speak(mensaje)
                        notificacion_siguiente = ahora + random.uniform(13.0, 21.0)
            else:
                notification_overlay.hide()
                if not compact:
                    # Una anécdota conserva su espacio completo; los diálogos normales esperan.
                    if not (getattr(dialogos, "es_historia", False) and ahora < dialogos.hasta):
                        dialogos.es_historia = False
                        dialogos.actualizar(ahora, busy=(voz.is_busy or assistant_voice_active))
                    historia = historias.update(
                        ahora,
                        busy=(ahora < dialogos.hasta or voz.is_busy or assistant_voice_active)
                    )
                    if historia and ajustes.get("dialogues_enabled", True):
                        dialogos.ultima = historia["text"]
                        dialogos.hasta = ahora + historia["duration"]
                        dialogos.siguiente = ahora + random.uniform(12.0, 20.0)
                        dialogos.es_historia = True
                        memoria.record_event("story_" + historia["id"])
                        memoria.record_dialogue(dialogos.ultima)
                    elif ahora >= dialogos.hasta:
                        dialogos.es_historia = False
                    dialogos.dibujar(pantalla, ahora)
            fuera_de_foco_anterior = fuera_de_foco
        elif assistant_voice_active:
            # Mantiene Cryonix en silencio, pero permite mostrar su respuesta al comando.
            fuera_de_foco_anterior = False
            if assistant_reply_text and ahora < assistant_reply_until:
                dialogos.ultima = assistant_reply_text
                dialogos.hasta = assistant_reply_until
                dialogos.es_historia = False
                if not window_modes.is_focused():
                    dialogos.dibujar_burbuja(pantalla, ahora)
                else:
                    dialogos.dibujar(pantalla, ahora)
            else:
                dialogos.ultima = ""
                dialogos.es_historia = False
        else:
            fuera_de_foco_anterior = False
            dialogos.ultima = ""
            dialogos.es_historia = False
            notification_overlay.hide()
        hacker.update(tiempo_comportamiento)
        if hacker.active:
            travesura = hacker.take_prank(tiempo_comportamiento)
            if travesura:
                if travesura == "cursor":
                    hostile_prank_until = ahora + 1.6
                elif travesura == "glitch":
                    fin_glitch, prox_glitch = ahora + 1.1, ahora + 1.3
                elif travesura == "dialogue":
                    dialogos.ultima = random.choice((
                        "¿ME ESTABAS IGNORANDO? QUÉ FALTA DE RESPETO.",
                        "SYSTEM OVERRIDE... mentira, solo quería llamar tu atención.",
                        "No mires tanto el código. MÍRAME A MÍ.",
                        "He cambiado de canal. ¿Te gusta el ruido?",
                    ))
                    dialogos.hasta = ahora + 4.5
                    dialogos.siguiente = ahora + 8.0
                elif travesura == "blink":
                    parpadeos.extend((ahora, ahora + 0.10, ahora + 0.22))
                elif travesura == "stare":
                    aviso_travesura = "HOSTILE TAKEOVER // TE ESTOY MIRANDO"
                    aviso_hasta = ahora + 2.0
                hacker.message = random.choice(hacker.MESSAGES)
        if hacker.active:
            dibujar_hacker_theme(pantalla, ahora)
        menu.draw(pantalla)
        dibujar_hacker_overlay(pantalla, hacker, hacker_font, tiempo_comportamiento)
        if ahora < hostile_prank_until:
            # Cursor falso: la broma es visual; el puntero real nunca se mueve.
            px, py = pygame.mouse.get_pos()
            fx, fy = min(W-24, px+34), min(H-24, py+24)
            pygame.draw.polygon(pantalla, (255, 55, 170), [(fx, fy), (fx+2, fy+22), (fx+8, fy+16), (fx+15, fy+25), (fx+20, fy+21), (fx+13, fy+13), (fx+22, fy+11)], 2)
            prank_label = ui.render("NOPE", True, (255, 95, 190))
            pantalla.blit(prank_label, (max(4, fx-4), max(4, fy-25)))
        if hostile.angry:
            tint = pygame.Surface((W, H), pygame.SRCALPHA)
            tint.fill((150, 0, 25, 38))
            pantalla.blit(tint, (0, 0))
            angry_text = ui.render("CRYONIX // ESTADO HOSTIL", True, (255, 95, 115))
            pantalla.blit(angry_text, (18, 18))
            line = ui.render("AH, ¿YA VOLVISTE?", True, (255, 175, 185))
            pantalla.blit(line, line.get_rect(midbottom=(W/2, H-42)))
        if compact:
            # Asa de arrastre: discreta, sin barra de título ni controles.
            asa = pygame.Rect(W//2-34, 2, 68, 18)
            pygame.draw.rect(pantalla, (12, 7, 29, 185), asa, border_radius=8)
            for dx in (-9, 0, 9):
                pygame.draw.circle(pantalla, (185, 135, 255), (W//2+dx, 11), 2)
            if preguntar:
                # Consentimiento sin texto: ✓ permite; × rechaza. S/N siguen funcionando.
                yb = H-22
                pygame.draw.circle(pantalla, (18, 10, 35), (25, yb), 12)
                pygame.draw.circle(pantalla, (95, 235, 185), (25, yb), 10, 2)
                pygame.draw.line(pantalla, (130, 255, 205), (20, yb), (24, yb+4), 2)
                pygame.draw.line(pantalla, (130, 255, 205), (24, yb+4), (31, yb-5), 2)
                pygame.draw.circle(pantalla, (18, 10, 35), (59, yb), 12)
                pygame.draw.circle(pantalla, (255, 100, 155), (59, yb), 10, 2)
                pygame.draw.line(pantalla, (255, 130, 175), (55, yb-4), (63, yb+4), 2)
                pygame.draw.line(pantalla, (255, 130, 175), (63, yb-4), (55, yb+4), 2)
        else:
            dibujar_marco_cryonix(pantalla, ahora)
        # El micrófono activo silencia diálogos espontáneos e historias.
        if assistant_voice_active and ahora >= assistant_reply_until:
            assistant_reply_text = ""
            dialogos.ultima = ""
            dialogos.es_historia = False
        if assistant_voice_active:
            texto_actual = assistant_reply_text if ahora < assistant_reply_until else ""
        else:
            texto_actual = dialogos.ultima if ajustes.get("dialogues_enabled", True) else ""
        if texto_actual and texto_actual != ultimo_hablado and ahora < dialogos.hasta:
            if ajustes.get("voice_enabled", False):
                voz.speak(texto_actual)
            ultimo_hablado = texto_actual
        # El texto permanece visible mientras Edge TTS genera/reproduce el audio.
        if voz.is_busy and texto_actual:
            dialogos.hasta = max(dialogos.hasta, ahora + 0.20)
        if voz.is_busy and notification_overlay.visible and notification_overlay.current_text:
            # La burbuja no desaparece antes de que termine su lectura.
            notification_overlay.show(notification_overlay.current_text, 1.0)
        elif not texto_actual or ahora >= dialogos.hasta:
            ultimo_hablado = ""
        # Mientras escucha, no ocultes la confirmación por tener Cryonix enfocado.
        notification_overlay.update(
            focused=window_modes.is_focused() and not assistant_voice_active
            and ahora >= notificacion_forzada_hasta
        )
        if assistant_voice_active:
            # Panel persistente y animado: deja claro que Cryonix interrumpió
            # sus diálogos y está esperando la voz del usuario.
            pulso_mic = 0.5 + 0.5 * math.sin(ahora * 5.5)
            panel_w, panel_h = min(W - 20, 330), 76
            panel_x = (W - panel_w) // 2
            panel_y = max(22, H - panel_h - 18)
            panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
            pygame.draw.rect(panel, (4, 18, 22, 235), (0, 0, panel_w, panel_h), border_radius=13)
            pygame.draw.rect(
                panel, (int(45 + 55 * pulso_mic), 235, 185, 245),
                (0, 0, panel_w, panel_h), 2, border_radius=13
            )
            mic_cx, mic_cy = 27, panel_h // 2
            pygame.draw.circle(panel, (25, 90, 78, 220), (mic_cx, mic_cy), 17 + int(3 * pulso_mic), 1)
            pygame.draw.rect(panel, (125, 255, 215), (mic_cx - 4, mic_cy - 11, 8, 19), border_radius=4)
            pygame.draw.arc(panel, (125, 255, 215), (mic_cx - 10, mic_cy - 5, 20, 23), math.pi, math.tau, 2)
            pygame.draw.line(panel, (125, 255, 215), (mic_cx, mic_cy + 17), (mic_cx, mic_cy + 22), 2)
            pygame.draw.line(panel, (125, 255, 215), (mic_cx - 6, mic_cy + 22), (mic_cx + 6, mic_cy + 22), 2)
            titulo_mic = pygame.font.SysFont("consolas", 15, bold=True).render("ESCUCHANDO", True, (135, 255, 220))
            detalle_mic = pygame.font.SysFont("consolas", 10, bold=True).render(
                "DI «CRYONIX» + TU COMANDO", True, (215, 245, 238)
            )
            panel.blit(titulo_mic, (55, 17))
            panel.blit(detalle_mic, (55, 42))
            pantalla.blit(panel, (panel_x, panel_y))
        pygame.display.flip()
        reloj.tick(30)

    assistant_listener.close()
    sonidos_tema.close()
    voz.close()

if __name__ == "__main__":
    main()