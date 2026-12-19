# CME-ACREDITATION Workspace Rules

## 1. Git Synchronization (Session Start & End)
- Automatic hooks in `.agents/hooks.json` pull the latest `origin/main` at session start (`SessionStart`) and commit/push any remaining uncommitted updates at session end (`Stop`).
- At major research milestones (protocol lock, database search exports, screening decisions, data extraction, statistical synthesis, manuscript updates), create clean, descriptive commits and push to `origin/main` directly rather than relying solely on the end-of-session safety net.
- Never commit secrets, API keys, `.env` files, or large temporary build caches.

## 2. Prospective Systematic Review Integrity
- **Do NOT alter locked prospective protocol files** under `protocol/` (covered by `protocol/PROTOCOL_SHA256.txt` and tagged at `v0.1.0-protocol-locked`) after the protocol lock.
- Any post-lock methodological adjustment MUST be documented transparently as a dated entry in `protocol/AMENDMENTS.md` with justification and impact assessment, preserving the original locked files intact.
- Never execute database searches until the user explicitly confirms the protocol lock / external registration step is complete.
- Every search run must log exact UTC timestamps, database versions/endpoints, verbatim query strings, and raw hit counts under `search/logs/` to preserve an auditable prospective timeline.
