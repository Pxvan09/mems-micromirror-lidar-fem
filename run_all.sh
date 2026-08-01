#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; assert sys.version_info.major==3' >/dev/null 2>&1; then PY=python3; else PY=python; fi
"$PY" -m pip install -e . >/dev/null
"$PY" -m scripts.generate_synthetic_exports
"$PY" -m scripts.run_full_analysis
"$PY" -m pytest -q
