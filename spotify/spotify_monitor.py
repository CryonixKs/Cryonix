"""Detección de la sesión multimedia de Spotify mediante Windows GSMTC.

No usa la API web de Spotify ni necesita iniciar sesión. La integración es
opcional: si faltan los paquetes WinRT, Cryonix sigue funcionando normalmente.
"""
from __future__ import annotations

import asyncio
import threading
import time


class SpotifyMonitor:
    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self.available = False
        self.playing = False
        self.title = ""
        self.artist = ""
        self.album = ""
        self.genres = []
        self.track_number = 0
        self.audio_level = 0.0
        self.error = ""
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._worker, daemon=True, name="CryonixSpotify")
        self._thread.start()
        self._audio_thread = threading.Thread(target=self._audio_worker, daemon=True, name="CryonixSpotifyAudio")
        self._audio_thread.start()

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "available": self.available,
                "playing": self.playing if self.enabled else False,
                "title": self.title,
                "artist": self.artist,
                "album": self.album,
                "genres": list(self.genres),
                "track_number": self.track_number,
                "audio_level": self.audio_level if self.enabled and self.playing else 0.0,
                "error": self.error,
            }

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = bool(enabled)

    def close(self) -> None:
        self._stop.set()

    def _audio_worker(self) -> None:
        """Lee el pico de la sesión Spotify, nunca el audio global del PC."""
        meter = None
        next_refresh = 0.0
        com_initialized = False
        try:
            import comtypes
            from pycaw.pycaw import AudioUtilities, IAudioMeterInformation
            comtypes.CoInitialize()
            com_initialized = True
            while not self._stop.is_set():
                if not self.enabled or not self.playing:
                    meter = None
                    next_refresh = 0.0
                    self._publish(audio_level=0.0)
                    time.sleep(0.08)
                    continue

                now = time.monotonic()
                if now >= next_refresh:
                    meter = None
                    try:
                        for session in AudioUtilities.GetAllSessions():
                            process = session.Process
                            if process is None:
                                continue
                            try:
                                process_name = process.name().lower()
                            except Exception:
                                continue
                            if process_name == "spotify.exe":
                                meter = session._ctl.QueryInterface(IAudioMeterInformation)
                                break
                    except Exception:
                        meter = None
                    next_refresh = now + 1.0

                level = 0.0
                if meter is not None:
                    try:
                        level = max(0.0, min(1.0, float(meter.GetPeakValue())))
                    except Exception:
                        meter = None
                        next_refresh = 0.0
                self._publish(audio_level=level)
                time.sleep(0.045)
        except Exception as exc:
            self._publish(audio_level=0.0, error=f"Visualizador Spotify no disponible: {type(exc).__name__}")
        finally:
            if com_initialized:
                try:
                    comtypes.CoUninitialize()
                except Exception:
                    pass

    def _publish(self, **values) -> None:
        with self._lock:
            for key, value in values.items():
                setattr(self, key, value)

    def _worker(self) -> None:
        try:
            asyncio.run(self._run())
        except Exception as exc:
            self._publish(available=False, playing=False,
                          error=f"Spotify no disponible: {type(exc).__name__}")

    async def _run(self) -> None:
        try:
            from winrt.windows.media.control import (
                GlobalSystemMediaTransportControlsSessionManager as SessionManager,
                GlobalSystemMediaTransportControlsSessionPlaybackStatus as PlaybackStatus,
            )
        except ImportError:
            self._publish(
                available=False,
                error="Falta WinRT. Instala los paquetes indicados en requirements.txt.",
            )
            return

        self._publish(available=True, error="")
        manager = await SessionManager.request_async()

        while not self._stop.is_set():
            if not self.enabled:
                self._publish(playing=False)
                await asyncio.sleep(1.0)
                continue

            try:
                sessions = manager.get_sessions()
                spotify = next(
                    (s for s in sessions
                     if "spotify" in (s.source_app_user_model_id or "").lower()),
                    None,
                )
                if spotify is None:
                    self._publish(playing=False, title="", artist="", album="", genres=[], track_number=0)
                else:
                    info = spotify.get_playback_info()
                    playing = info.playback_status == PlaybackStatus.PLAYING
                    if playing:
                        media = await spotify.try_get_media_properties_async()
                        self._publish(
                            playing=True,
                            title=media.title or "Reproduciendo en Spotify",
                            artist=media.artist or "Artista desconocido",
                            album=media.album_title or "",
                            genres=list(getattr(media, "genres", []) or []),
                            track_number=int(getattr(media, "album_track_number", 0) or 0),
                            error="",
                        )
                    else:
                        self._publish(playing=False)
            except Exception as exc:
                self._publish(playing=False, error=f"Sesión multimedia: {type(exc).__name__}")

            await asyncio.sleep(1.2)
