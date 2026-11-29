#!/bin/bash
# Double-click on macOS (or run ./run_mac.command on Linux)
cd "$(dirname "$0")"
if [ ! -f .venv/ready.txt ]; then
  echo "Setting up SnapDoc for the first time - this takes about a minute..."
  python3 -m venv .venv || { echo "Python 3 is required: https://www.python.org/downloads/"; read -p "Press Enter to close"; exit 1; }
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/python -m pip install -r requirements.txt || { echo "Installing packages failed."; read -p "Press Enter to close"; exit 1; }
  touch .venv/ready.txt
fi
exec .venv/bin/python app.py
