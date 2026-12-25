"""Pequeños fallos de idioma de Cryonix. Todo es local y determinista salvo el azar."""
from __future__ import annotations
import random

LANGUAGE_LINES = {
    "english": (
        "Wait... what was I saying?",
        "System online. Brain offline.",
        "I meant to say that in Spanish.",
        "Oops. Wrong language again.",
        "Do not question the subtitles.",
    ),
    "japanese": (
        "えっと…何を言ってたっけ？",
        "システム正常。言語が迷子。",
        "ちょっと待って、今のは違う。",
        "また言語を間違えた。",
        "これは仕様です。たぶん。",
    ),
    "korean": (
        "어… 내가 뭐라고 했지?",
        "시스템 정상. 언어 오류.",
        "잠깐, 방금 그건 아니야.",
        "또 언어를 잘못 골랐어.",
        "이건 기능이야. 아마도.",
    ),
    "chinese": (
        "等等……我刚才说到哪了？",
        "系统正常，语言迷路了。",
        "稍等，刚才说错了。",
        "我又切错语言了。",
        "这是功能，不是故障。大概。",
    ),
}

class LanguageGlitch:
    """Rara confusión lingüística: 10% por mensaje, sin servicios externos."""

    def __init__(self, chance: float = 0.10):
        self.chance = max(0.0, min(1.0, float(chance)))

    def apply(self, message: str, force: bool = False) -> str:
        if not message or (not force and random.random() >= self.chance):
            return message
        language = random.choice(tuple(LANGUAGE_LINES))
        foreign = random.choice(LANGUAGE_LINES[language])
        # A veces Cryonix cambia de idioma a mitad de frase; otras, se desvía por completo.
        if random.random() < 0.72:
            words = message.split()
            if len(words) > 3:
                cut = random.randint(1, len(words) - 1)
                return " ".join(words[:cut]) + "… " + foreign
        return foreign
