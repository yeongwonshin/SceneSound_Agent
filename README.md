# T1-5 Multi-track Video-to-Audio Description Agent

The primary goal is not simply to “generate high-quality audio directly from video,” but to build a **multi-track audio description generation, validation, and submission package** that can be demonstrated reliably in a competition setting.

## Key Features

- Parse video-scene JSON input
- Generate SFX prompts from visual events
- Generate ambience based on scene type
- Generate a music bed based on video style
- Generate speech and narration from text overlays
- Generate foley from moving objects
- Apply ducking rules based on speech and SFX priority
- Generate a multi-track timeline JSON submission file
- Generate a human-readable SRT timeline
- Generate an automated evaluation report
- Include unit tests

## Project Structure

```text
t1_5_multitrack_v2a_agent/
├── data/
│   └── sample_video.json              # Sample input
├── outputs/                           # Generated outputs
├── scripts/
│   └── run_demo.sh                    # Demo execution script
├── src/v2a_multitrack/
│   ├── cli.py                         # CLI entry point
│   ├── evaluator.py                   # Evaluation metric calculation
│   ├── io.py                          # JSON/SRT input and output
│   ├── pipeline.py                    # End-to-end pipeline
│   ├── planner.py                     # Multi-track cue generation
│   ├── resolver.py                    # Conflict resolution and ducking
│   └── schemas.py                     # Data structures
├── tests/
│   └── test_pipeline.py               # Unit tests
├── pyproject.toml
└── README.md
```

## Running the Project

```bash
cd t1_5_multitrack_v2a_agent
PYTHONPATH=src python -m v2a_multitrack.cli \
  --input data/sample_video.json \
  --outdir outputs \
  --prefix demo_uiq_001
```

Or:

```bash
./scripts/run_demo.sh
```

## Running Tests

```bash
cd t1_5_multitrack_v2a_agent
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*.py'
```

## Output Files

- `outputs/demo_uiq_001_submission.json`
  - Multi-track cues and an evaluation report for competition submission
- `outputs/demo_uiq_001_timeline.srt`
  - A timeline that is easy for humans to review

## Example Input JSON

```json
{
  "video_id": "demo_uiq_001",
  "title": "Rainy office sprint demo",
  "duration": 18.0,
  "language": "ko-KR",
  "style": "documentary",
  "segments": [
    {
      "start": 0.0,
      "end": 5.0,
      "scene_type": "street",
      "camera_motion": "tracking",
      "objects": ["person", "vehicle"],
      "visual_events": ["rain", "footsteps", "car_pass"],
      "text_overlay": "Rainy morning commute"
    }
  ]
}
```

## Key Differentiator

This project does more than generate a simple “video description.” It is a **Multi-track V2A Planning Agent** that decomposes visual information into track-specific audio intents, resolves timing conflicts and priority across tracks, and produces automated evaluation scores.

A strong presentation flow is:

1. Traditional Video-to-Audio systems often rely on a single combined prompt, making it difficult to control conflicts among sound effects, ambience, music, and speech.
2. This system divides the video into scenes and separates the output into speech, SFX, ambience, music, and foley tracks.
3. Speech and important SFX receive higher priority, while music and ambience are automatically ducked to reduce interference.
4. The output is exported as JSON and SRT, making it easy to connect to an audio-generation model or competition evaluation server.
5. The automated evaluation report quantifies coverage, diversity, and conflicts, supporting both research-oriented tasks and implementation-focused demonstrations.

## Advanced Improvement Ideas

- Real video input: Scene segmentation with PySceneDetect and OpenCV
- Object and action recognition: YOLO, Grounding DINO, VideoMAE, and InternVideo
- Text recognition: Automatic extraction of `text_overlay` using OCR
- Audio generation: Integration with AudioLDM, Tango, MusicGen, Bark, or TTS
- Advanced evaluation: CLAP score, AudioCaps similarity, and human preference ranking
- UI: Streamlit workflow for upload → timeline → evaluation report visualization
