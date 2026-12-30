"""Print the ACE-Step version to download, from the text in ACESTEP_VERSION.

^0.1.8 becomes the newest release that is semver compatible (0.1.8 or later, below 0.2.0).
An empty file means DEFAULT_RANGE. A commit hash, tag or branch is printed unchanged.
"""
import re
import subprocess
import sys
from pathlib import Path

REPO = "https://github.com/ACE-Music/ACE-Step-1.5.git"
DEFAULT_RANGE = "^0.1.8"


def newest_compatible(wanted, tags):
    """Newest vX.Y.Z tag allowed by ^wanted, or None. Pre-releases are ignored."""
    low = tuple(int(n) for n in re.fullmatch(r"\^v?(\d+)\.(\d+)\.(\d+)", wanted).groups())
    fixed = next((i for i, n in enumerate(low) if n), 2) + 1  # the first non-zero number may not change
    found = [tuple(int(n) for n in m.groups()) for t in tags if (m := re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", t))]
    ok = [v for v in found if v >= low and v[:fixed] == low[:fixed]]
    return "v%d.%d.%d" % max(ok) if ok else None


def main():
    wanted = (Path(__file__).resolve().parent.parent / "ACESTEP_VERSION").read_text(encoding="utf-8-sig").strip() or DEFAULT_RANGE
    if not wanted.startswith("^"):
        print(wanted)
        return 0
    if not re.fullmatch(r"\^v?\d+\.\d+\.\d+", wanted):
        print(f"ACESTEP_VERSION: write a range like {DEFAULT_RANGE}, not {wanted}", file=sys.stderr)
        return 1
    out = subprocess.run(["git", "ls-remote", "--tags", "--refs", REPO], capture_output=True, text=True)
    if out.returncode:
        print(out.stderr.strip() or "Could not read the ACE-Step releases.", file=sys.stderr)
        return 1
    version = newest_compatible(wanted, re.findall(r"refs/tags/(\S+)", out.stdout))
    if not version:
        print(f"No ACE-Step release matches {wanted}", file=sys.stderr)
        return 1
    print(version)
    return 0


if __name__ == "__main__":
    sys.exit(main())
