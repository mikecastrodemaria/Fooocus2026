#!/usr/bin/env bash
# crispz-sdxl : update (lot 4). Fast forward of the current branch when update_check.py
# --guard says it is safe (custom-19: never over a locally modified file), then the
# requirements. torch is left alone.
cd "$(dirname "$0")" || exit 1
if [ -n "${FOOOCUS_PYTHON:-}" ]; then PYTHON="$FOOOCUS_PYTHON"
elif [ -x "./.venv/bin/python" ]; then PYTHON="./.venv/bin/python"
elif [ -x "./venv/bin/python" ]; then PYTHON="./venv/bin/python"
else PYTHON="python3"
fi
echo "[update] branch: $(git rev-parse --abbrev-ref HEAD 2>/dev/null || { echo 'not a git checkout'; exit 1; })"
git fetch --quiet || echo "[update] WARNING: GitHub unreachable, local state kept"
"$PYTHON" -s update_check.py --guard
rc=$?
if [ "$rc" -eq 11 ]; then
    echo "[update] BLOCKED: a commit to fetch touches a file modified here. Nothing changed (git status)."
    exit 11
fi
git pull --ff-only || { echo "[update] pull failed, nothing changed"; exit 1; }
echo "[update] requirements"
"$PYTHON" -m pip install -r requirements_versions.txt --quiet
"$PYTHON" -m pip install -r requirements_crispz.txt --quiet || echo "[update] WARNING: insightface not installed, faces stay off"
echo
"$PYTHON" -s fooocus_protocol.py doctor
