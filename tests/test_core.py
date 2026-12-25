"""Pruebas básicas de los sistemas que no dependen de Pygame."""
import tempfile
import unittest
from pathlib import Path

from memory.memory_manager import MemoryManager
from personality.personality_engine import PersonalityEngine
from reactions.reaction_manager import ReactionManager
from settings.settings_manager import SettingsManager
from behavior.behavior_manager import BehaviorManager


class CryonixCoreTests(unittest.TestCase):
    def test_settings_persist(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            settings = SettingsManager(path)
            settings.set("mischief_level", 4)
            loaded = SettingsManager(path)
            self.assertEqual(loaded.get("mischief_level"), 4)

    def test_memory_records_events(self):
        with tempfile.TemporaryDirectory() as folder:
            memory = MemoryManager(Path(folder) / "memory.json")
            memory.record_event("frame_skip")
            self.assertEqual(memory.event_count("frame_skip"), 1)
            self.assertTrue(memory.recently_seen("frame_skip"))

    def test_reactions_avoid_immediate_repeat(self):
        with tempfile.TemporaryDirectory() as folder:
            memory = MemoryManager(Path(folder) / "memory.json")
            reactions = ReactionManager(memory)
            first = reactions.choose("frame_skip")
            second = reactions.choose("frame_skip")
            self.assertNotEqual(first, second)

    def test_personality_reacts_to_glitch(self):
        personality = PersonalityEngine()
        before = personality.state.curiosity
        personality.react_to_glitch()
        self.assertGreater(personality.state.curiosity, before)

    def test_level_zero_disables_unexpected_events(self):
        manager = BehaviorManager(level=0, enabled=True)
        manager.next_check = 0
        event, _ = manager.update()
        self.assertIsNone(event)


if __name__ == "__main__":
    unittest.main()
