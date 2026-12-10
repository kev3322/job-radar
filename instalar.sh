#!/usr/bin/env bash
# job-radar installer for macOS and Linux:  bash instalar.sh   (add --terminal to skip the window)
set -euo pipefail
cd "$(dirname "$0")"

PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
    PY="$c"; break
  fi
done
if [ -z "$PY" ]; then
  echo "Necesitas Python 3.10 o más nuevo / You need Python 3.10+:"
  if [ "$(uname)" = "Darwin" ]; then
    echo "  https://www.python.org/downloads/  (o / or: brew install python python-tk)"
  else
    echo "  sudo apt install python3 python3-venv python3-tk   (Debian/Ubuntu)"
    echo "  sudo dnf install python3 python3-tkinter            (Fedora)"
  fi
  exit 1
fi

if [ ! -x .venv/bin/python ]; then
  echo "Preparando... / Preparing..."
  "$PY" -m venv .venv || { echo "Falta venv / venv missing: sudo apt install python3-venv"; exit 1; }
fi
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet .

if ! .venv/bin/python -c 'import tkinter' 2>/dev/null; then
  echo "(Sin ventana: falta tkinter, te pregunto aquí. / No window: tkinter missing, asking here.)"
fi
exec .venv/bin/python -m job_radar setup --home "$PWD" "$@"
