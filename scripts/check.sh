#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/agent_guard.py --cached
swift package dump-package >/dev/null
