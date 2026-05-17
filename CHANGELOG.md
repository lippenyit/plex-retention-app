# Changelog

## Unreleased

### Added
- Initial project scaffold: FastAPI backend + React frontend
- Docker + Docker Compose deployment configuration
- SQLite database with Alembic migration setup
- Per-library retention configuration (retention_days, dry_run, quarantine, watchlist protection, allowed_paths, cron schedule)
- Plex API integration: library listing, item fetching, watchlist check, library scan
- Core retention decision engine with full rule chain
- Quarantine mode: move files to /quarantine before permanent deletion
- APScheduler-based cron scheduling (per-library)
- Daily quarantine purge job
- Run history with per-movie audit trail (decision + reason)
- Manual per-movie exclusions (never_delete, ignore_once, delete_next)
- Simple password-based admin authentication (session cookie)
- Admin UI: Dashboard, Libraries, Candidates, Quarantine, Run History, Settings pages
- Filesystem path safety enforcement (allowlist-based)
- Unit tests for retention logic and path safety

### Changed

### Fixed

### Removed
