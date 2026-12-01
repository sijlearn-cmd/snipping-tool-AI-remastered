#!/bin/bash
# Double-click on macOS (or run ./run_mac.command on Linux)
# First run: creates a private .venv and installs SnapDoc into it (pip install -e .).
# ready-v2.txt (not ready.txt) so venvs made by the old version get updated once.
cd "$(dirname "$0")"
if [ ! -f .venv/ready-v2.txt ]; then
  echo "Setting up SnapDoc for the first time - this takes about a minute..."
  python3 -m venv .venv || { echo "Python 3 is required: https://www.python.org/downloads/"; read -p "Press Enter to close"; exit 1; }
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/python -m pip install -e . || { echo "Installing packages failed."; read -p "Press Enter to close"; exit 1; }
  touch .venv/ready-v2.txt
fi
exec .venv/bin/python -m snapdoc
