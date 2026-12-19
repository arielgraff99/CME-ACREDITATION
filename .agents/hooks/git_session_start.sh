#!/usr/bin/env bash
# Antigravity SessionStart hook: sync CME-ACREDITATION from GitHub (origin/main).
# Reads JSON payload from stdin; emits strict protojson on stdout.
set -uo pipefail

# Drain stdin (required by hook contract)
cat >/dev/null || true

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
LOG_FILE="$SCRIPT_DIR/git_sync.log"

log() {
  printf '[%s] [SessionStart] %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$*" >> "$LOG_FILE"
}

cd "$REPO_ROOT" || exit 0

STATUS_MSG="Git session start check completed."

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  BRANCH="$(git symbolic-ref --short HEAD 2>/dev/null || echo 'main')"
  if git remote get-url origin >/dev/null 2>&1; then
    if ! git config --get remote.origin.fetch >/dev/null 2>&1; then
      git config remote.origin.fetch '+refs/heads/*:refs/remotes/origin/*'
    fi
    if git fetch origin --quiet 2>>"$LOG_FILE"; then
      if git show-ref --verify --quiet "refs/remotes/origin/${BRANCH}"; then
        if [ -z "$(git status --porcelain 2>/dev/null)" ]; then
          if git pull --ff-only origin "${BRANCH}" --quiet 2>>"$LOG_FILE"; then
            HEAD_SHA="$(git rev-parse --short HEAD 2>/dev/null || echo 'none')"
            STATUS_MSG="Git session start sync: pulled latest origin/${BRANCH} cleanly (HEAD ${HEAD_SHA})."
            log "$STATUS_MSG"
          else
            STATUS_MSG="Git session start sync: origin/${BRANCH} diverged; manual rebase/merge needed."
            log "$STATUS_MSG"
          fi
        else
          STATUS_MSG="Git session start sync: fetched origin/${BRANCH}, skipped pull because working tree has local uncommitted edits."
          log "$STATUS_MSG"
        fi
      else
        STATUS_MSG="Git session start sync: remote origin/${BRANCH} not yet initialized."
        log "$STATUS_MSG"
      fi
    else
      STATUS_MSG="Git session start sync: git fetch failed (check network/auth)."
      log "$STATUS_MSG"
    fi
  fi
fi

# Emit strict SessionStart protojson response
python3 -c 'import json, sys; print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": sys.argv[1]}}]}))' "$STATUS_MSG"
