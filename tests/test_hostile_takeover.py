"""Pruebas unitarias del evento HOSTILE TAKEOVER."""
import tempfile
import unittest
from pathlib import Path
from testing.hostile_takeover import HostileTakeover

class HostileTakeoverTests(unittest.TestCase):
    def test_first_close_is_intercepted_and_second_closes(self):
        with tempfile.TemporaryDirectory() as folder:
            event = HostileTakeover(Path(folder) / "state.json")
            self.assertFalse(event.handle_close_attempt())
            self.assertTrue(event.angry)
            self.assertTrue(event.handle_close_attempt())

    def test_angry_state_survives_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "state.json"
            first = HostileTakeover(path)
            self.assertFalse(first.handle_close_attempt())
            second = HostileTakeover(path)
            self.assertTrue(second.angry)
            self.assertTrue(second.handle_close_attempt())

    def test_apology_clears_angry_state(self):
        with tempfile.TemporaryDirectory() as folder:
            event = HostileTakeover(Path(folder) / "state.json")
            event.handle_close_attempt()
            event.apologize()
            self.assertFalse(event.angry)
            self.assertTrue(event.handle_close_attempt())

if __name__ == "__main__":
    unittest.main()
