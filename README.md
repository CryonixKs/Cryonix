# Cryonix

**No te ayuda. Te molesta.**

Cryonix es una mascota digital de escritorio con estética glitchcore. Su motor visual original se conserva en `Cryonix_eye.py`; los módulos separan personalidad, memoria local, planificación de comportamientos, reacciones y configuración.

## Requisitos

- Python 3.10+
- pygame
- opencv-python (opcional, solo para usar la cámara)

Instalación:

```bash
pip install pygame
pip install "opencv-python<5"  # opcional
```

Ejecución:

```bash
python Cryonix_eye.py
```

## Configuración

Pulsa **TAB** para abrir el panel **CRYONIX // SETTINGS**. Los cambios se guardan automáticamente en `~/.cryonix/settings.json`.

Desde el panel puedes controlar:
- Nivel de travesura (0–4).
- Frecuencia de comportamientos imprevistos.
- Activar o pausar todos los comportamientos.
- Activar o desactivar individualmente Frame Skip, Iris Escape, Expression Desync, Temporal Desync y The Stare.
- Diálogos espontáneos.
- Cámara.
- Intensidad de glitches visuales.

Los sistemas de detección de juegos, Spotify y reconocimiento de pantalla aparecen como funciones en desarrollo; todavía no están conectados.

## Estructura

- `Cryonix_eye.py`: renderizado y bucle principal del ojo.
- `behavior/`: planificación de comportamientos imprevistos.
- `glitches/`: efectos visuales asociados a eventos.
- `personality/`: estados de personalidad simulados.
- `reactions/`: diálogos de reacción.
- `memory/`: memoria persistente local.
- `settings/`: configuración local y panel de ajustes.

Los datos se guardan localmente y no se suben al repositorio.

## Controles

- `TAB`: abrir/cerrar configuración.
- `C`: activar/desactivar cámara.
- `G`: cambiar intensidad visual del glitch.
- `M`: recorrer el nivel de travesura de 0 a 4.
- `R`: activar la rotura visual del ojo.
- `V`: mostrar/ocultar la vista previa de cámara.
- `ESPACIO` o clic: parpadear.
- `F`: pantalla completa.
- `ESC`: salir.

## Estado

Desarrollo experimental. Los comportamientos imprevistos son anomalías visuales simuladas: no congelan el equipo ni interfieren con otras aplicaciones. El panel de ajustes está integrado, pero esta versión todavía requiere pruebas en Windows.
