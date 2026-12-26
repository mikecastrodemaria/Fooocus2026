#!/usr/bin/env bash
# crispz-sdxl : boot check (lot 4), Mac / Linux. GPU, czp doctor, then the choice of UI.
cd "$(dirname "$0")" || exit 1
echo "==================================================="
echo "   crispz-sdxl - boot check"
echo "==================================================="
if [ -n "${FOOOCUS_PYTHON:-}" ]; then PYTHON="$FOOOCUS_PYTHON"
elif [ -x "./.venv/bin/python" ]; then PYTHON="./.venv/bin/python"
elif [ -x "./venv/bin/python" ]; then PYTHON="./venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then PYTHON="python3"
else echo "[boot] no Python: run install.sh first"; exit 1
fi
echo "[boot] GPU:"
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader 2>/dev/null \
    || echo "   no nvidia-smi (Mac, AMD or no driver): the engine runs on MPS/CPU or use run_crispz.sh --fake"
echo
"$PYTHON" -s fooocus_protocol.py doctor
doctor=$?
echo
if [ "$doctor" -eq 0 ]; then
    printf "[boot] the Fooocus app is up. Open the crispz UI on it? [Y/n] "
    read -r ans
    case "$ans" in n|N) exit 0;; *) exec ./run_crispz.sh;; esac
fi
echo "[boot] no instance yet. f = Fooocus (run.sh), c = crispz UI alone, b = both, q = quit"
printf "   choice [f/c/b/q] "
read -r ans
case "$ans" in
    f|F) exec ./run.sh;;
    c|C) exec ./run_crispz.sh;;
    b|B)
        ./run.sh &
        echo "[boot] waiting for Fooocus to bind its endpoints (up to 3 minutes)..."
        for _ in $(seq 1 36); do
            "$PYTHON" -s fooocus_protocol.py caps --remote http://127.0.0.1:7865 >/dev/null 2>&1 && break
            sleep 5
        done
        exec ./run_crispz.sh;;
    *) exit 0;;
esac
