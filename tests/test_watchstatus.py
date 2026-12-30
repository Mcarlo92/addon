import os
import tempfile
import unittest

from lib.sqlitedict import SqliteDict
from platformcode.watchstatus import (
    episode_watch_key,
    has_reached_watched_threshold,
    is_episode_watched,
    set_episode_watched,
    should_track_playback,
)


class VideoItem(object):
    def __init__(self, **attributes):
        self.__dict__.update(attributes)


class WatchedThresholdTests(unittest.TestCase):
    def test_does_not_mark_before_threshold(self):
        self.assertFalse(has_reached_watched_threshold(79, 100, 0.8))

    def test_marks_at_threshold(self):
        self.assertTrue(has_reached_watched_threshold(80, 100, 0.8))

    def test_marks_at_end_of_playback(self):
        self.assertTrue(has_reached_watched_threshold(100, 100, 0.8))

    def test_does_not_mark_without_a_known_duration(self):
        self.assertFalse(has_reached_watched_threshold(100, 0, 0.8))

    def test_episode_watch_state_prefers_series_name_and_episode_numbers(self):
        item = VideoItem(
            contentType='episode',
            infoLabels={
                'tmdb_id': '42', 'tvshowtitle': 'Example Show',
                'season': 2, 'episode': 3,
            },
            contentSeason=2,
            contentEpisodeNumber=3,
        )
        self.assertEqual(episode_watch_key(item), 'episode:name:example show:2x3')

    def test_episode_watch_state_falls_back_to_series_name(self):
        item = VideoItem(
            contentType='episode',
            infoLabels={'season': '01', 'episode': '02'},
            contentSeason=1,
            contentEpisodeNumber=2,
            contentSerieName='  Example   Show ',
        )
        self.assertEqual(episode_watch_key(item), 'episode:name:example show:1x2')

    def test_episode_watch_state_can_be_set_and_cleared(self):
        item = VideoItem(
            contentType='episode',
            infoLabels={'tmdb_id': '42', 'season': 1, 'episode': 1},
        )
        watched_items = {}
        self.assertTrue(set_episode_watched(item, watched_items))
        self.assertTrue(is_episode_watched(item, watched_items))
        self.assertTrue(set_episode_watched(item, watched_items, False))
        self.assertFalse(is_episode_watched(item, watched_items))

    def test_watch_state_matches_episode_and_series_identifiers(self):
        played = VideoItem(
            contentType='episode',
            infoLabels={
                'tmdb_id': 'episode-101', 'tvshowtitle': 'Danger Force',
                'season': 1, 'episode': 1,
            },
        )
        listed = VideoItem(
            contentType='episode',
            infoLabels={
                'tmdb_id': 'series-42', 'tvshowtitle': 'Danger Force',
                'season': 1, 'episode': 1,
            },
        )
        watched_items = {}
        self.assertTrue(set_episode_watched(played, watched_items))
        self.assertTrue(is_episode_watched(listed, watched_items))

    def test_watch_state_reads_identifier_only_entries_created_by_previous_version(self):
        item = VideoItem(
            contentType='episode',
            infoLabels={
                'tmdb_id': '42', 'tvshowtitle': 'Example Show',
                'season': 1, 'episode': 1,
            },
        )
        old_key = 'episode:tmdb_id:42:1x1'
        self.assertTrue(is_episode_watched(item, {old_key: True}))

    def test_watch_state_persists_across_sqlite_reopen(self):
        item = VideoItem(
            contentType='episode',
            infoLabels={
                'tmdb_id': 'episode-101', 'tvshowtitle': 'Danger Force',
                'season': 1, 'episode': 1,
            },
        )
        descriptor, path = tempfile.mkstemp(suffix='.sqlite')
        os.close(descriptor)
        watched_items = None
        try:
            watched_items = SqliteDict(path, 'watched', autocommit=True)
            self.assertTrue(set_episode_watched(item, watched_items))
            watched_items.close()
            watched_items = None

            watched_items = SqliteDict(path, 'watched', autocommit=True)
            self.assertTrue(is_episode_watched(item, watched_items))
        finally:
            if watched_items is not None:
                watched_items.close()
            if os.path.exists(path):
                os.remove(path)

    def test_non_episode_or_unidentified_items_have_no_watch_key(self):
        movie = VideoItem(contentType='movie', infoLabels={'tmdb_id': '42'})
        unknown_episode = VideoItem(contentType='episode', infoLabels={})
        self.assertIsNone(episode_watch_key(movie))
        self.assertIsNone(episode_watch_key(unknown_episode))

    def test_plugin_playback_monitor_is_enabled_for_episodes_only(self):
        episode = VideoItem(contentType='episode')
        movie = VideoItem(contentType='movie')
        self.assertTrue(should_track_playback(episode, 'plugin://video'))
        self.assertFalse(should_track_playback(movie, 'plugin://video'))
        self.assertTrue(should_track_playback(movie, 'https://video'))


if __name__ == "__main__":
    unittest.main()
