#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHONPATH="$ROOT/src" python -m v2a_multitrack.cli \
  --input "$ROOT/data/sample_video.json" \
  --outdir "$ROOT/outputs" \
  --prefix demo_uiq_001
