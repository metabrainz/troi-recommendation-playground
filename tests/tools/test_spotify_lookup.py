from unittest import TestCase

from troi.tools.spotify_lookup import _convert_spotify_tracks_to_json


class SpotifyLookupTestCase(TestCase):

    def test_new_item_format(self):
        entries = [{"item": {"name": "Song A", "artists": [{"name": "X"}, {"name": "Y"}]}}]
        self.assertEqual(_convert_spotify_tracks_to_json(entries),
                         [{"recording_name": "Song A", "artist_name": "X, Y"}])

    def test_old_track_format(self):
        entries = [{"track": {"name": "Song B", "artists": [{"name": "Z"}]}}]
        self.assertEqual(_convert_spotify_tracks_to_json(entries),
                         [{"recording_name": "Song B", "artist_name": "Z"}])

    def test_entry_without_song_is_skipped(self):
        entries = [{"item": None}, {"added_at": "2026-01-01"}]
        self.assertEqual(_convert_spotify_tracks_to_json(entries), [])
