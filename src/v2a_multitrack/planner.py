from __future__ import annotations

from collections import Counter

from .schemas import Segment, TrackCue, VideoSpec

EVENT_TO_SFX = {
    "door_open": "short creaking door open, close perspective, dry indoor reverb",
    "footsteps": "soft footsteps synchronized to movement, natural room tone",
    "rain": "dense rain drops on pavement and distant wet traffic",
    "car_pass": "car pass-by with doppler shift from left to right",
    "phone_vibrate": "subtle phone vibration on wooden desk",
    "crowd_cheer": "small crowd cheer swell, not overpowering narration",
    "paper_rustle": "brief paper rustle and page flip",
    "keyboard_typing": "light keyboard typing with office room tone",
    "explosion": "cinematic low-frequency impact followed by debris tail",
    "water_splash": "bright water splash and droplets",
}

SCENE_TO_AMBIENCE = {
    "street": "urban ambience with distant traffic, light wind, and spatial depth",
    "office": "quiet office ambience with low HVAC hum and distant keyboard noise",
    "home": "warm indoor ambience with subtle room tone",
    "nature": "wide natural ambience with birds, wind, and open air",
    "sports": "stadium ambience with distant crowd bed",
    "medical": "clean clinical room tone, soft equipment beep far in background",
    "unknown": "neutral cinematic room tone",
}

STYLE_TO_MUSIC = {
    "cinematic": "minimal cinematic pulse, restrained tension, no melody conflict",
    "documentary": "soft documentary underscore, warm pads, low distraction",
    "educational": "clean light educational bed, optimistic and unobtrusive",
    "dramatic": "slow dramatic texture, rising intensity under key moments",
    "none": "",
}

IMPORTANT_EVENTS = {"explosion", "crowd_cheer", "water_splash", "car_pass", "door_open"}


def generate_cues(video: VideoSpec) -> list[TrackCue]:
    """Create multi-track audio-description cues from visual segment metadata.

    This is intentionally deterministic for hackathon judging and regression tests.
    Real visual/audio models can be plugged in before this stage.
    """
    cues: list[TrackCue] = []
    cues.extend(_ambience_cues(video))
    cues.extend(_music_cues(video))
    for seg in video.segments:
        cues.extend(_segment_sfx(seg))
        cues.extend(_segment_foley(seg))
        maybe_speech = _segment_speech(seg, video.language)
        if maybe_speech:
            cues.append(maybe_speech)
    return sorted(cues, key=lambda c: (c.start, c.track, c.prompt))


def _ambience_cues(video: VideoSpec) -> list[TrackCue]:
    cues: list[TrackCue] = []
    for seg in video.segments:
        prompt = SCENE_TO_AMBIENCE.get(seg.scene_type, SCENE_TO_AMBIENCE["unknown"])
        cues.append(
            TrackCue(
                track="ambience",
                start=seg.start,
                end=seg.end,
                prompt=prompt,
                priority="medium",
                gain_db=-12.0,
                tags=[seg.scene_type, "background", "continuous"],
            )
        )
    return cues


def _music_cues(video: VideoSpec) -> list[TrackCue]:
    prompt = STYLE_TO_MUSIC.get(video.style, STYLE_TO_MUSIC["documentary"])
    if not prompt:
        return []
    return [
        TrackCue(
            track="music",
            start=0.0,
            end=video.duration,
            prompt=prompt,
            priority="low",
            gain_db=-18.0,
            tags=[video.style, "underscore"],
        )
    ]


def _segment_sfx(seg: Segment) -> list[TrackCue]:
    cues: list[TrackCue] = []
    counts = Counter(seg.visual_events)
    for event, count in counts.items():
        if event not in EVENT_TO_SFX:
            continue
        prompt = EVENT_TO_SFX[event]
        priority = "high" if event in IMPORTANT_EVENTS else "medium"
        # Put short effects near the beginning; repeated effects fill the segment.
        if count == 1:
            start = seg.start + min(0.25, seg.duration * 0.1)
            end = min(seg.end, start + min(1.2, max(0.4, seg.duration * 0.35)))
        else:
            start, end = seg.start, seg.end
        cues.append(
            TrackCue(
                track="sfx",
                start=round(start, 2),
                end=round(end, 2),
                prompt=prompt,
                priority=priority,
                gain_db=-6.0 if priority == "high" else -9.0,
                tags=[event, "visual-sync"],
            )
        )
    return cues


def _segment_foley(seg: Segment) -> list[TrackCue]:
    cues: list[TrackCue] = []
    moving_objects = {"person", "runner", "doctor", "student", "dog", "vehicle"} & set(seg.objects)
    if moving_objects and seg.camera_motion in {"tracking", "handheld", "pan"}:
        cues.append(
            TrackCue(
                track="foley",
                start=seg.start,
                end=seg.end,
                prompt="movement foley matched to visible body/object motion, subtle cloth and handling noise",
                priority="medium",
                gain_db=-11.0,
                tags=["motion", seg.camera_motion],
            )
        )
    return cues


def _segment_speech(seg: Segment, language: str) -> TrackCue | None:
    if not seg.text_overlay:
        return None
    prefix = "Korean narration" if language.lower().startswith("ko") else "English narration"
    return TrackCue(
        track="speech",
        start=seg.start,
        end=min(seg.end, seg.start + max(1.5, min(4.0, seg.duration * 0.7))),
        prompt=f"{prefix}: clearly read and summarize on-screen text '{seg.text_overlay}' in one concise sentence",
        priority="critical",
        gain_db=-3.0,
        tags=["text-overlay", "accessibility", language],
    )
