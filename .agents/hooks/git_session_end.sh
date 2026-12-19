#!/usr/bin/env bash
# Antigravity Stop hook: commit any remaining tracked/untracked project changes
# and push to GitHub (origin/main) when a session/turn finishes cleanly.
# Reads JSON payload from stdin; emits strict protojson on stdout.
set -uo pipefail

PAYLOAD="$(cat || true)"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
LOG_FILE="$SCRIPT_DIR/git_sync.log"

log() {
  printf '[%s] [Stop] %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$*" >> "$LOG_FILE"
}

# Only auto-sync on normal, idle turn completion (skip ERROR / USER_CANCELED).
SHOULD_SYNC="$(python3 -c '
import json, sys
try:
    data = json.loads(sys.argv[1]) if sys.argv[1].strip() else {}
except Exception:
    data = {}
reason = data.get("terminationReason", "NO_TOOL_CALL")
idle = data.get("fullyIdle", True)
print("yes" if (reason == "NO_TOOL_CALL" and idle is True) else "no")
' "$PAYLOAD" 2>/dev/null || echo "yes")"

if [ "$SHOULD_SYNC" = "yes" ] && cd "$REPO_ROOT" && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  BRANCH="$(git symbolic-ref --short HEAD 2>/dev/null || echo 'main')"

  # Stage any new or modified non-ignored files
  if [ -n "$(git status --porcelain 2>/dev/null)" ]; then
    git add -A 2>>"$LOG_FILE" || true
    if ! git diff --cached --quiet 2>/dev/null; then
      CHANGED_COUNT="$(git diff --cached --name-only | wc -l | tr -d ' ')"
      STAMP="$(date -u '+%Y-%m-%d %H:%M UTC')"
      git commit -m "chore(sync): auto-save session updates (${STAMP}, ${CHANGED_COUNT} file(s))" --quiet 2>>"$LOG_FILE" || true
      log "Committed ${CHANGED_COUNT} file(s) on ${BRANCH}."
    fi
  fi

  # Push if ahead of origin (or if remote branch does not exist yet and we have a commit)
  if git rev-parse --verify HEAD >/dev/null 2>&1 && git remote get-url origin >/dev/null 2>&1; then
    if ! git config --get remote.origin.fetch >/dev/null 2>&1; then
      git config remote.origin.fetch '+refs/heads/*:refs/remotes/origin/*'
    fi
    git fetch origin --quiet 2>>"$LOG_FILE" || true
    if git show-ref --verify --quiet "refs/remotes/origin/${BRANCH}"; then
      AHEAD="$(git rev-list --count "origin/${BRANCH}..HEAD" 2>/dev/null || echo '0')"
      if [ "${AHEAD}" -gt 0 ]; then
        git pull --rebase --autostash origin "${BRANCH}" --quiet 2>>"$LOG_FILE" || true
        if git push origin "${BRANCH}" --quiet 2>>"$LOG_FILE"; then
          log "Pushed ${AHEAD} commit(s) to origin/${BRANCH}."
        else
          log "WARNING: git push to origin/${BRANCH} failed."
        fi
      fi
    else
      if git push -u origin "${BRANCH}" --quiet 2>>"$LOG_FILE"; then
        log "Initialized and pushed branch ${BRANCH} to origin."
      else
        log "WARNING: initial git push to origin/${BRANCH} failed."
      fi
    fi
  fi
fi

# Always allow stop (never trap the agent in a loop)
printf '{"decision":"stop"}\n'
