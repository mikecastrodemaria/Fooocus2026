#!/usr/bin/env bash
# crispz-sdxl : the family UI (app.py). Drives the running Fooocus2026 app when
# there is one (run.sh), else loads the SDXL engine itself. Options: app.py --help.
cd "$(dirname "$0")" || exit 1
if [ -n "$FOOOCUS_PYTHON" ]; then PYTHON="$FOOOCUS_PYTHON"
elif [ -x "./.venv/bin/python" ]; then PYTHON="./.venv/bin/python"
elif [ -x "./venv/bin/python" ]; then PYTHON="./venv/bin/python"
elif [ -x "./python_embeded/bin/python" ]; then PYTHON="./python_embeded/bin/python"
elif command -v python3.10 >/dev/null 2>&1; then PYTHON="python3.10"
elif command -v python3 >/dev/null 2>&1; then PYTHON="python3"
else PYTHON="python"
fi
exec "$PYTHON" -s app.py "$@"
