#!/usr/bin/env bash
set -euo pipefail

# No general deployment path is permitted for this isolated switch.
exec python tools/verify_preparedness_settings.py "$@"
