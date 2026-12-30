import os
import tempfile
import unittest

from lib.sqlitedict import SqliteDict
from platformcode.episodeplayback import next_episode_from_queue, should_advance_after_dialog


class Episode(object):
    def __init__(self, season, number):
        self.contentType = 'episode'
        self.contentSeason = season
        self.contentEpisodeNumber = number
        self.contentSerieName = 'Example Show'
        self.infoLabels = {
            'season': season,
            'episode': number,
            'tvshowtitle': 'Example Show',
        }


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

    def test_selects_the_following_episode_from_the_displayed_queue(self):
        first = Episode(1, 1)
        second = Episode(1, 2)
        third = Episode(1, 3)
        self.assertIs(next_episode_from_queue(second, [first, second, third]), third)

    def test_queue_does_not_advance_from_last_or_unmatched_episode(self):
        first = Episode(1, 1)
        second = Episode(1, 2)
        self.assertIsNone(next_episode_from_queue(second, [first, second]))
        self.assertIsNone(next_episode_from_queue(Episode(2, 1), [first, second]))

    def test_queue_does_not_advance_into_another_series(self):
        first = Episode(1, 1)
        other_series = Episode(1, 1)
        other_series.contentSerieName = 'Another Show'
        other_series.infoLabels['tvshowtitle'] = 'Another Show'
        second = Episode(1, 2)
        self.assertIs(next_episode_from_queue(first, [first, other_series, second]), second)

    def test_queue_matches_episodes_with_different_show_identifiers(self):
        current = Episode(1, 1)
        current.infoLabels['tmdb_id'] = 'episode-101'
        next_episode = Episode(1, 2)
        next_episode.infoLabels['tmdb_id'] = 'series-42'
        following = Episode(1, 3)
        following.infoLabels['tmdb_id'] = 'episode-103'
        queue = [current, next_episode, following]
        self.assertIs(next_episode_from_queue(current, queue), next_episode)
        self.assertIs(next_episode_from_queue(next_episode, queue), following)

    def test_episode_queue_survives_database_close_and_reopen(self):
        current = Episode(1, 1)
        next_episode = Episode(1, 2)
        descriptor, path = tempfile.mkstemp(suffix='.sqlite')
        os.close(descriptor)
        queue_db = None
        try:
            queue_db = SqliteDict(path, 'player', autocommit=True)
            queue_db['episode_queue'] = [current, next_episode]
            queue_db.close()
            queue_db = None

            queue_db = SqliteDict(path, 'player', autocommit=True)
            episode_queue = queue_db['episode_queue']
            self.assertEqual(next_episode_from_queue(current, episode_queue).contentEpisodeNumber, 2)
        finally:
            if queue_db is not None:
                queue_db.close()
            if os.path.exists(path):
                os.remove(path)


if __name__ == "__main__":
    unittest.main()
