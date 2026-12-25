import unittest

from testing.ambient_behavior import AmbientBehavior


class AmbientBehaviorTests(unittest.TestCase):
    def test_force_look_sets_a_temporary_gaze(self):
        ambient = AmbientBehavior()
        ambient.force_look(100.0)
        self.assertGreater(ambient.look_until, 100.0)
        self.assertGreater(ambient.next_look, ambient.look_until)

    def test_gaze_returns_to_cursor_after_effect(self):
        ambient = AmbientBehavior()
        ambient.force_look(100.0)
        self.assertEqual(ambient.adjust_gaze(0.2, -0.1, ambient.look_until + 0.01), (0.2, -0.1))

    def test_gaze_coordinates_stay_bounded(self):
        ambient = AmbientBehavior()
        ambient.force_look(100.0)
        x, y = ambient.adjust_gaze(0.0, 0.0, 101.0)
        self.assertGreaterEqual(x, -1.0)
        self.assertLessEqual(x, 1.0)
        self.assertGreaterEqual(y, -1.0)
        self.assertLessEqual(y, 1.0)


if __name__ == "__main__":
    unittest.main()
