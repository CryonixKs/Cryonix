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
        self.error = ""
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._worker, daemon=True, name="CryonixSpotify")
        self._thread.start()

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "available": self.available,
                "playing": self.playing if self.enabled else False,
                "title": self.title,
                "artist": self.artist,
                "album": self.album,
                "error": self.error,
            }

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = bool(enabled)

    def close(self) -> None:
        self._stop.set()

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
                    self._publish(playing=False, title="", artist="", album="")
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
                            error="",
                        )
                    else:
                        self._publish(playing=False)
            except Exception as exc:
                self._publish(playing=False, error=f"Sesión multimedia: {type(exc).__name__}")

            await asyncio.sleep(1.2)
