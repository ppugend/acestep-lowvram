#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v git >/dev/null || { echo "Git is missing."; exit 1; }
command -v uv >/dev/null || { echo "uv is missing: https://docs.astral.sh/uv/getting-started/installation/"; exit 1; }
ver=$(uv run -q --no-project python launcher/resolve_version.py)
echo "Getting ACE-Step $ver"
[ -d ACE-Step-1.5/.git ] || git init -q ACE-Step-1.5
git -C ACE-Step-1.5 fetch -q --depth 1 https://github.com/ACE-Music/ACE-Step-1.5.git "$ver"
# Replace ACE-Step's own files even if they were edited. Models, songs and settings stay.
git -C ACE-Step-1.5 -c advice.detachedHead=false checkout -q -f FETCH_HEAD
git -C ACE-Step-1.5 clean -fdq -- acestep
echo "Installing libraries (several GB the first time)"
(cd ACE-Step-1.5 && uv sync)
ACE-Step-1.5/.venv/bin/python launcher/check.py
echo "Setup finished. Run ./start.sh. The first start also downloads the models (about 10 GB)."
