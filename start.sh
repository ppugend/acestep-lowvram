#!/usr/bin/env bash
cd "$(dirname "$0")"
[ -x ACE-Step-1.5/.venv/bin/python ] || { echo "Run ./setup.sh first."; exit 1; }
exec ACE-Step-1.5/.venv/bin/python launcher/launch.py "$@"
