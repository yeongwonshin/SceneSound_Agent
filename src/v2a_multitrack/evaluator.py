from __future__ import annotations

from .resolver import count_major_conflicts
from .schemas import EvaluationReport, TrackCue, VideoSpec

ESSENTIAL_TRACKS = {"ambience", "sfx", "music"}


def evaluate(video: VideoSpec, cues: list[TrackCue]) -> EvaluationReport:
    notes: list[str] = []

    temporal_valid = sum(1 for c in cues if 0 <= c.start < c.end <= video.duration)
    temporal_validity = temporal_valid / max(1, len(cues))
    if temporal_validity < 1.0:
        notes.append("Some cues are outside the video duration or have invalid timestamps.")

    event_count = sum(len(s.visual_events) for s in video.segments)
    covered_events = _covered_visual_events(video, cues)
    visual_coverage = covered_events / max(1, event_count)
    if visual_coverage < 0.7:
        notes.append("Visual event coverage is below 70%; add more synchronized SFX/foley cues.")

    used_tracks = {c.track for c in cues}
    track_diversity = len(used_tracks & ESSENTIAL_TRACKS) / len(ESSENTIAL_TRACKS)
    if "speech" in used_tracks:
        track_diversity = min(1.0, track_diversity + 0.1)
    if track_diversity < 0.8:
        notes.append("Track diversity is weak; use at least ambience, SFX, and music/foley where appropriate.")

    major_conflicts = count_major_conflicts(cues)
    conflict_penalty = min(1.0, major_conflicts / max(1, len(cues)))
    if major_conflicts:
        notes.append(f"Detected {major_conflicts} major overlapping conflicts.")

    final_score = (
        0.30 * temporal_validity
        + 0.35 * visual_coverage
        + 0.25 * track_diversity
        + 0.10 * (1.0 - conflict_penalty)
    )
    final_score = round(final_score, 4)
    if final_score >= 0.85:
        notes.append("Competition-ready: strong temporal validity, coverage, and track balance.")
    elif final_score >= 0.7:
        notes.append("Usable baseline: improve coverage or mixing conflicts for higher ranking.")
    else:
        notes.append("Needs improvement before submission.")

    return EvaluationReport(
        temporal_validity=round(temporal_validity, 4),
        visual_coverage=round(visual_coverage, 4),
        track_diversity=round(track_diversity, 4),
        conflict_penalty=round(conflict_penalty, 4),
        final_score=final_score,
        notes=notes,
    )


def _covered_visual_events(video: VideoSpec, cues: list[TrackCue]) -> int:
    covered = 0
    for seg in video.segments:
        for event in seg.visual_events:
            if any(
                event in cue.tags
                and cue.track in {"sfx", "foley"}
                and cue.start < seg.end
                and cue.end > seg.start
                for cue in cues
            ):
                covered += 1
    return covered
