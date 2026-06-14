from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Literal

TrackName = Literal["speech", "sfx", "ambience", "music", "foley"]
Priority = Literal["low", "medium", "high", "critical"]


@dataclass(frozen=True)
class Segment:
    start: float
    end: float
    visual_events: list[str]
    objects: list[str] = field(default_factory=list)
    scene_type: str = "unknown"
    camera_motion: str = "static"
    text_overlay: str | None = None

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)


@dataclass(frozen=True)
class VideoSpec:
    video_id: str
    title: str
    duration: float
    language: str
    style: str
    segments: list[Segment]


@dataclass(frozen=True)
class TrackCue:
    track: TrackName
    start: float
    end: float
    prompt: str
    priority: Priority
    gain_db: float = 0.0
    pan: float = 0.0
    tags: list[str] = field(default_factory=list)

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)


@dataclass(frozen=True)
class EvaluationReport:
    temporal_validity: float
    visual_coverage: float
    track_diversity: float
    conflict_penalty: float
    final_score: float
    notes: list[str]


@dataclass(frozen=True)
class GenerationResult:
    video: VideoSpec
    cues: list[TrackCue]
    report: EvaluationReport
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
