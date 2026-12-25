# Cryonix

**No te ayuda. Te molesta.**

Cryonix es una mascota digital de escritorio con estética glitchcore. Su motor visual original se conserva en `Cryonix_eye.py`; los módulos nuevos separan personalidad, memoria local, planificación de comportamientos y reacciones.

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

## Estructura

- `Cryonix_eye.py`: renderizado y bucle principal del ojo.
- `behavior/`: planificación de comportamientos imprevistos.
- `glitches/`: efectos visuales asociados a eventos.
- `personality/`: estados de personalidad simulados.
- `reactions/`: diálogos de reacción.
- `memory/`: memoria persistente local.
- `settings/`: configuración local.

Los datos se guardan en `~/.cryonix/` y no se suben al repositorio.

## Estado

Desarrollo experimental. Los eventos son anomalías visuales simuladas: no congelan el equipo ni interfieren con otras aplicaciones.

## Controles

- `C`: activar/desactivar cámara (con consentimiento explícito).
- `G`: cambiar intensidad visual del glitch.
- `M`: recorrer el nivel de travesura de 0 a 4.
- `R`: activar la rotura visual del ojo.
- `V`: mostrar/ocultar la vista previa de cámara.
- `ESPACIO` o clic: parpadear.
- `F`: pantalla completa.
- `ESC`: salir.

Los niveles de travesura se guardan localmente. En esta primera integración, el nivel regula únicamente anomalías visuales y reacciones de Cryonix. El nivel 4 desbloquea además el evento **STARE**, en el que Cryonix deja de seguir el cursor durante unos instantes.
