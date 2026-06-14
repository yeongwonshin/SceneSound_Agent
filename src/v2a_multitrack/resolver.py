from __future__ import annotations

from .schemas import TrackCue

DUCKING_RULES = {
    "speech": {"music": -10.0, "ambience": -5.0, "sfx": -3.0, "foley": -4.0},
    "sfx": {"music": -4.0, "ambience": -2.0},
}


def resolve_conflicts(cues: list[TrackCue]) -> list[TrackCue]:
    """Apply deterministic audio-mixing rules such as narration ducking.

    The function does not split cues. It lowers gain for lower-priority tracks when
    they overlap with speech or high-priority SFX. This keeps the output easy to
    inspect in JSON/SRT form during judging.
    """
    resolved: list[TrackCue] = []
    for cue in cues:
        gain = cue.gain_db
        tags = list(cue.tags)
        for controller in cues:
            if cue is controller:
                continue
            if not _overlaps(cue, controller):
                continue
            rules = DUCKING_RULES.get(controller.track, {})
            if cue.track in rules and _priority_rank(controller.priority) >= _priority_rank(cue.priority):
                gain = min(gain, cue.gain_db + rules[cue.track])
                if "ducked" not in tags:
                    tags.append("ducked")
        resolved.append(
            TrackCue(
                track=cue.track,
                start=cue.start,
                end=cue.end,
                prompt=cue.prompt,
                priority=cue.priority,
                gain_db=round(gain, 1),
                pan=cue.pan,
                tags=tags,
            )
        )
    return sorted(resolved, key=lambda c: (c.start, c.track, c.prompt))


def count_major_conflicts(cues: list[TrackCue]) -> int:
    conflicts = 0
    for i, a in enumerate(cues):
        for b in cues[i + 1 :]:
            if not _overlaps(a, b):
                continue
            if a.track == b.track and a.priority in {"high", "critical"} and b.priority in {"high", "critical"}:
                conflicts += 1
            if {a.track, b.track} == {"speech", "sfx"} and a.priority == b.priority == "critical":
                conflicts += 1
    return conflicts


def _overlaps(a: TrackCue, b: TrackCue) -> bool:
    return max(a.start, b.start) < min(a.end, b.end)


def _priority_rank(priority: str) -> int:
    return {"low": 0, "medium": 1, "high": 2, "critical": 3}.get(priority, 0)
