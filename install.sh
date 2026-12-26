#!/usr/bin/env bash
# crispz-sdxl : installation (lot 4), Mac / Linux. Idempotent.
# Python 3.10 or 3.11 (the pinned torch and gradio have no wheels past 3.12), a .venv,
# torch (TORCH_COMMAND overrides, e.g. cu128 for an RTX 5090, or the CPU/MPS build on Mac),
# requirements_versions.txt, requirements_crispz.txt (insightface), config.txt, czp doctor.
set -u
cd "$(dirname "$0")" || exit 1
echo "==================================================="
echo "   crispz-sdxl - install"
echo "==================================================="

if [ -n "${FOOOCUS_PYTHON:-}" ]; then PYTHON="$FOOOCUS_PYTHON"
elif [ -x "./.venv/bin/python" ]; then PYTHON="./.venv/bin/python"
elif [ -x "./venv/bin/python" ]; then PYTHON="./venv/bin/python"
else
    for candidate in python3.11 python3.10; do
        if command -v "$candidate" >/dev/null 2>&1; then BASE="$candidate"; break; fi
    done
    if [ -z "${BASE:-}" ]; then
        echo "[install] ERROR: python3.10 or python3.11 is required (pinned torch and gradio)."; exit 1
    fi
    echo "[install] creating .venv with $BASE"
    "$BASE" -m venv .venv || exit 1
    PYTHON="./.venv/bin/python"
fi
echo "[install] python: $PYTHON ($("$PYTHON" --version 2>&1))"
"$PYTHON" -m pip install --upgrade pip wheel --quiet

if [ "$(uname -s)" = "Darwin" ]; then
    DEFAULT_TORCH="pip install torch==2.1.0 torchvision==0.16.0"
else
    DEFAULT_TORCH="pip install torch==2.1.0 torchvision==0.16.0 --extra-index-url https://download.pytorch.org/whl/cu121"
fi
TORCH_COMMAND="${TORCH_COMMAND:-$DEFAULT_TORCH}"
if "$PYTHON" -c "import torch" >/dev/null 2>&1; then
    echo "[install] torch already present, kept (set TORCH_COMMAND and remove it to change)"
else
    echo "[install] $TORCH_COMMAND"
    # shellcheck disable=SC2086
    "$PYTHON" -m $TORCH_COMMAND || { echo "[install] ERROR: torch install failed"; exit 1; }
fi

echo "[install] requirements_versions.txt"
"$PYTHON" -m pip install -r requirements_versions.txt || { echo "[install] ERROR: Fooocus requirements failed"; exit 1; }
echo "[install] requirements_crispz.txt (insightface for the faces op)"
"$PYTHON" -m pip install -r requirements_crispz.txt \
    || echo "[install] WARNING: insightface did not install: faces stay off (caps.supports.faces false), everything else works."

if [ ! -f config.txt ]; then
    cp config-sample.txt config.txt
    echo "[install] config.txt created from config-sample.txt (edit crispz.out_dir, ports...)"
fi

echo
echo "[install] diagnosis:"
"$PYTHON" -s fooocus_protocol.py doctor
echo
echo "[install] done. run.sh = Fooocus UI, run_crispz.sh = crispz UI, czp.sh = CLI."
