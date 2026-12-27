"""
Diagnóstico directo del micrófono para Cryonix.
Ejecutar desde la raíz del repositorio:
    python testing/test_microphone.py

Mide el nivel de audio capturado por PortAudio sin usar reconocimiento de voz.
"""
import math
import struct
import sys
import time

try:
    import pyaudio
except ImportError:
    print("Falta PyAudio. Instálalo con: python -m pip install PyAudio")
    raise SystemExit(1)


def rms_level(raw: bytes) -> float:
    usable = len(raw) - (len(raw) % 2)
    if usable <= 0:
        return 0.0
    samples = struct.unpack("<" + "h" * (usable // 2), raw[:usable])
    return math.sqrt(sum(sample * sample for sample in samples) / len(samples))


audio = pyaudio.PyAudio()
inputs = []
try:
    print("\n=== MICRÓFONOS DE ENTRADA DISPONIBLES ===")
    for index in range(audio.get_device_count()):
        info = audio.get_device_info_by_index(index)
        if int(info.get("maxInputChannels", 0)) > 0:
            item = {
                "index": index,
                "name": str(info.get("name", f"Dispositivo {index}")),
                "rate": int(info.get("defaultSampleRate", 44100)),
                "channels": min(1, int(info.get("maxInputChannels", 1))),
            }
            inputs.append(item)
            print(f'[{index}] {item["name"]} | {item["rate"]} Hz')

    if not inputs:
        print("\nWindows/PortAudio no informa ningún micrófono de entrada.")
        raise SystemExit(2)

    try:
        default_index = int(audio.get_default_input_device_info()["index"])
    except Exception:
        default_index = None

    preferred = next(
        (d for d in inputs if "ch321" in d["name"].casefold()),
        next((d for d in inputs if d["index"] == default_index), inputs[0]),
    )
    print(f'\nDispositivo sugerido: [{preferred["index"]}] {preferred["name"]}')
    choice = input(
        f'Pulsa Enter para probarlo o escribe otro índice: '
    ).strip()
    selected = preferred
    if choice:
        try:
            wanted = int(choice)
            selected = next(d for d in inputs if d["index"] == wanted)
        except (ValueError, StopIteration):
            print("Índice no válido; se usará el dispositivo sugerido.")

    print(f'\nProbando [{selected["index"]}] {selected["name"]}.')
    print("Habla durante 10 segundos; prueba también a dar una palmada cerca del micrófono.")
    print("Los valores RMS deberían subir al hablar.\n")

    stream = audio.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=selected["rate"],
        input=True,
        input_device_index=selected["index"],
        frames_per_buffer=1024,
    )
    try:
        started = time.monotonic()
        last_report = started
        levels = []
        while time.monotonic() - started < 10:
            data = stream.read(1024, exception_on_overflow=False)
            level = rms_level(data)
            levels.append(level)
            now = time.monotonic()
            if now - last_report >= 0.8:
                print(f"Nivel de entrada RMS: {level:8.1f}")
                last_report = now
    finally:
        stream.stop_stream()
        stream.close()

    peak = max(levels, default=0.0)
    average = sum(levels) / max(1, len(levels))
    print("\n=== RESULTADO ===")
    print(f"Nivel promedio: {average:.1f}")
    print(f"Nivel máximo:   {peak:.1f}")
    if peak < 30:
        print("No se detectó señal apreciable. Revisa permisos, mute físico y entrada seleccionada en Windows.")
    elif peak < 150:
        print("Hay señal, pero es débil. Revisa el nivel de entrada y la ganancia del micrófono.")
    else:
        print("Se detectó señal de audio. El problema probablemente está en el detector de frases/reconocimiento de Cryonix.")
finally:
    audio.terminate()
