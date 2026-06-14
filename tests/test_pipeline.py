import unittest
from pathlib import Path

from v2a_multitrack.io import load_video_spec, cues_to_srt
from v2a_multitrack.pipeline import run_pipeline
from v2a_multitrack.planner import generate_cues
from v2a_multitrack.resolver import resolve_conflicts

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data" / "sample_video.json"


class PipelineTest(unittest.TestCase):
    def test_load_video_spec(self):
        video = load_video_spec(SAMPLE)
        self.assertEqual(video.video_id, "demo_uiq_001")
        self.assertEqual(len(video.segments), 3)
        self.assertEqual(video.duration, 18.0)

    def test_generate_multitrack_cues_contains_core_tracks(self):
        video = load_video_spec(SAMPLE)
        cues = generate_cues(video)
        tracks = {cue.track for cue in cues}
        self.assertTrue({"ambience", "music", "sfx", "speech"}.issubset(tracks))
        self.assertTrue(any("rain" in cue.tags for cue in cues))
        self.assertTrue(any(cue.track == "speech" and "비 오는 아침" in cue.prompt for cue in cues))

    def test_resolver_ducks_music_under_speech(self):
        video = load_video_spec(SAMPLE)
        cues = resolve_conflicts(generate_cues(video))
        music = [cue for cue in cues if cue.track == "music"]
        self.assertTrue(music)
        self.assertLess(music[0].gain_db, -18.0)
        self.assertIn("ducked", music[0].tags)

    def test_evaluator_score_is_competition_ready(self):
        video = load_video_spec(SAMPLE)
        result = run_pipeline(video)
        self.assertEqual(result.report.temporal_validity, 1.0)
        self.assertGreaterEqual(result.report.visual_coverage, 0.85)
        self.assertGreaterEqual(result.report.track_diversity, 1.0)
        self.assertGreaterEqual(result.report.final_score, 0.85)

    def test_srt_export_format(self):
        video = load_video_spec(SAMPLE)
        result = run_pipeline(video)
        srt = cues_to_srt(result.cues)
        self.assertIn("00:00:00,000 -->", srt)
        self.assertIn("[SPEECH", srt)


if __name__ == "__main__":
    unittest.main()
