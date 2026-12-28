import unittest

from platformcode.episodeplayback import should_advance_after_dialog


class EpisodePlaybackTests(unittest.TestCase):
    def setUp(self):
        self.next_episode = object()

    def test_advances_after_natural_episode_completion(self):
        self.assertTrue(should_advance_after_dialog(
            'episode', self.next_episode, True, False, 100, 100))

    def test_advances_when_user_requests_next_while_playing(self):
        self.assertTrue(should_advance_after_dialog(
            'episode', self.next_episode, True, True, 50, 100))

    def test_does_not_advance_when_playback_was_interrupted(self):
        self.assertFalse(should_advance_after_dialog(
            'episode', self.next_episode, True, False, 75, 100))

    def test_does_not_advance_when_user_cancels(self):
        self.assertFalse(should_advance_after_dialog(
            'episode', self.next_episode, False, False, 100, 100))

    def test_does_not_advance_movies(self):
        self.assertFalse(should_advance_after_dialog(
            'movie', self.next_episode, True, False, 100, 100))

    def test_does_not_advance_without_a_next_episode(self):
        self.assertFalse(should_advance_after_dialog(
            'episode', None, True, False, 100, 100))

    def test_allows_one_second_playback_position_tolerance(self):
        self.assertTrue(should_advance_after_dialog(
            'episode', self.next_episode, True, False, 99, 100))
        self.assertFalse(should_advance_after_dialog(
            'episode', self.next_episode, True, False, 98, 100))

    def test_does_not_advance_with_unknown_duration(self):
        self.assertFalse(should_advance_after_dialog(
            'episode', self.next_episode, True, False, 100, 0))


if __name__ == "__main__":
    unittest.main()
