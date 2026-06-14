from __future__ import annotations

from .evaluator import evaluate
from .planner import generate_cues
from .resolver import resolve_conflicts
from .schemas import GenerationResult, VideoSpec


def run_pipeline(video: VideoSpec) -> GenerationResult:
    raw_cues = generate_cues(video)
    resolved_cues = resolve_conflicts(raw_cues)
    report = evaluate(video, resolved_cues)
    return GenerationResult(
        video=video,
        cues=resolved_cues,
        report=report,
        metadata={
            "pipeline": [
                "load_video_spec",
                "scene_to_multitrack_cue_planning",
                "priority_based_ducking",
                "coverage_and_conflict_evaluation",
            ],
            "submission_format": "multi_track_audio_description_json+srt",
        },
    )
