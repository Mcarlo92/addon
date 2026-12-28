import unittest

from platformcode.watchstatus import has_reached_watched_threshold


class WatchedThresholdTests(unittest.TestCase):
    def test_does_not_mark_before_threshold(self):
        self.assertFalse(has_reached_watched_threshold(79, 100, 0.8))

    def test_marks_at_threshold(self):
        self.assertTrue(has_reached_watched_threshold(80, 100, 0.8))

    def test_marks_at_end_of_playback(self):
        self.assertTrue(has_reached_watched_threshold(100, 100, 0.8))

    def test_does_not_mark_without_a_known_duration(self):
        self.assertFalse(has_reached_watched_threshold(100, 0, 0.8))


if __name__ == "__main__":
    unittest.main()
