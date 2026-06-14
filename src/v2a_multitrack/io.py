from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .schemas import Segment, VideoSpec, TrackCue, GenerationResult, EvaluationReport


def load_video_spec(path: str | Path) -> VideoSpec:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    required = {"video_id", "title", "duration", "language", "style", "segments"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"Missing required fields: {sorted(missing)}")

    segments = [
        Segment(
            start=float(s["start"]),
            end=float(s["end"]),
            visual_events=list(s.get("visual_events", [])),
            objects=list(s.get("objects", [])),
            scene_type=s.get("scene_type", "unknown"),
            camera_motion=s.get("camera_motion", "static"),
            text_overlay=s.get("text_overlay"),
        )
        for s in data["segments"]
    ]
    return VideoSpec(
        video_id=str(data["video_id"]),
        title=str(data["title"]),
        duration=float(data["duration"]),
        language=str(data["language"]),
        style=str(data["style"]),
        segments=segments,
    )


def save_json(path: str | Path, payload: dict[str, Any]) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def cues_to_srt(cues: list[TrackCue]) -> str:
    lines: list[str] = []
    for idx, cue in enumerate(sorted(cues, key=lambda c: (c.start, c.track)), start=1):
        lines.append(str(idx))
        lines.append(f"{_ts(cue.start)} --> {_ts(cue.end)}")
        lines.append(f"[{cue.track.upper()} | {cue.priority} | {cue.gain_db:+.1f}dB] {cue.prompt}")
        lines.append("")
    return "\n".join(lines)


def save_srt(path: str | Path, cues: list[TrackCue]) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(cues_to_srt(cues), encoding="utf-8")


def _ts(seconds: float) -> str:
    ms_total = int(round(seconds * 1000))
    ms = ms_total % 1000
    sec_total = ms_total // 1000
    sec = sec_total % 60
    minute_total = sec_total // 60
    minute = minute_total % 60
    hour = minute_total // 60
    return f"{hour:02d}:{minute:02d}:{sec:02d},{ms:03d}"
