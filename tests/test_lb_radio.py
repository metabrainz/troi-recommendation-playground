import unittest
from unittest.mock import patch

from troi import Artist, ArtistCredit
from troi.patches.lb_radio import LBRadioPatch

NUM_RECS = 1000


class MockRecsService:
    """ Serves ranked recommendations. The user has listened to the ones with an even number. """

    slug = "recs"

    def fetch(self, user_name):
        return [{
            "recording_mbid": str(i),
            "latest_listened_at": "2026-01-01T00:00:00Z" if i % 2 == 0 else None
        } for i in range(NUM_RECS)]


def mock_recording_lookup(self, inputs):
    for r in inputs[0]:
        r.name = f"recording {r.mbid}"
        r.artist_credit = ArtistCredit(name=f"artist {r.mbid}", artists=[Artist(mbid=r.mbid)], artist_credit_id=int(r.mbid) + 1)
    return inputs[0]


class TestLBRadioRecs(unittest.TestCase):

    def generate(self, prompt, mode="easy"):
        """ Generate a playlist and return the ranks of its recordings, along with its name. """

        radio = LBRadioPatch({"prompt": prompt, "mode": mode, "token": None, "quiet": True, "min_recordings": 1})
        radio.register_service(MockRecsService())
        with patch("troi.musicbrainz.recording_lookup.RecordingLookupElement.read", mock_recording_lookup):
            playlist = radio.generate_playlist().playlists[0]

        return [int(r.mbid) for r in playlist.recordings], playlist.name

    def test_mode_option(self):
        for option, start, stop in (("easy", 0, 333), ("medium", 333, 666), ("hard", 666, 1000)):
            with self.subTest(option=option):
                ranks, name = self.generate(f"recs:(rob)::{option}")
                self.assertEqual(len(ranks), 50)
                self.assertTrue(all(start <= r < stop for r in ranks), ranks)
                # Neither listened nor unlistened was asked for, so there should be a mix of both
                self.assertEqual({r % 2 for r in ranks}, {0, 1})
                self.assertIn("rob's recommended songs", name)

    def test_listened_option_with_mode_in_any_order(self):
        for listened, remainder in (("listened", 0), ("unlistened", 1)):
            for options in (listened, f"{listened},hard", f"hard,{listened}"):
                with self.subTest(options=options):
                    ranks, name = self.generate(f"recs:(rob)::{options}")
                    self.assertEqual(len(ranks), 50)
                    self.assertEqual({r % 2 for r in ranks}, {remainder})
                    if "hard" in options:
                        self.assertTrue(all(r >= 666 for r in ranks), ranks)
                    self.assertIn(f"rob's previously {listened} recommended songs", name)

    def test_no_options(self):
        ranks, name = self.generate("recs:(rob)")
        self.assertEqual({r % 2 for r in ranks}, {0, 1})
        self.assertIn("rob's recommended songs", name)
