from __future__ import annotations

import argparse
from pathlib import Path

from .io import load_video_spec, save_json, save_srt
from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate multi-track Video-to-Audio description cues and evaluation report."
    )
    parser.add_argument("--input", required=True, help="Path to video metadata JSON.")
    parser.add_argument("--outdir", default="outputs", help="Directory for JSON/SRT outputs.")
    parser.add_argument("--prefix", default=None, help="Output filename prefix. Defaults to video_id.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    video = load_video_spec(args.input)
    result = run_pipeline(video)
    outdir = Path(args.outdir)
    prefix = args.prefix or video.video_id

    json_path = outdir / f"{prefix}_submission.json"
    srt_path = outdir / f"{prefix}_timeline.srt"
    save_json(json_path, result.to_dict())
    save_srt(srt_path, result.cues)

    print(f"video_id={video.video_id}")
    print(f"cues={len(result.cues)}")
    print(f"final_score={result.report.final_score}")
    print(f"json={json_path}")
    print(f"srt={srt_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
