#!/usr/bin/env bash
# SessionStart hook: pre-clone the playbook so the playbook skill finds it instantly.
# Never fails the session: on any problem it prints one line and exits 0.
set -u
DIR="${HOME}/ai-project-playbook"
REPO="https://github.com/sijlearn-cmd/ai-project-playbook"
PIN=$(sed -n 's/^- Playbook pin: *\([0-9a-f]\{7,40\}\).*/\1/p' "${CLAUDE_PROJECT_DIR:-.}/CLAUDE.md" 2>/dev/null | head -1)
REF="${PIN:-main}"

if [ ! -f "$DIR/playbook/SKILL.md" ]; then
  ok=0
  for wait in 0 5 15 45; do
    sleep "$wait"
    rm -rf "$DIR"
    if err=$(timeout 60 git clone -q --depth 1 "$REPO" "$DIR" 2>&1); then ok=1; break; fi
    # Not attached / no access: retrying will not help, so stop at once.
    case "$err" in *"could not read Username"*|*"not found"*|*"403"*) break ;; esac
  done
  if [ "$ok" = 0 ]; then
    echo "playbook: clone failed (not attached, or GitHub refused); skill will try add_repo, else use CLAUDE.md only."
    exit 0
  fi
fi

if timeout 60 git -C "$DIR" fetch -q --depth 1 origin "$REF" 2>/dev/null \
   && git -C "$DIR" checkout -q FETCH_HEAD 2>/dev/null; then
  echo "playbook: ready at $DIR ($REF)"
else
  echo "playbook: cloned at $DIR but could not update to $REF; using what is there."
fi
exit 0
