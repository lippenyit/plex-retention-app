# Plex Retention Manager — Architecture

## Overview

Single-container service with a FastAPI backend and a React frontend (served as
static files from the same container in production). Data is stored in SQLite
under the `/config` volume.

## Component Map

```
┌──────────────────────────────────────────────────────────────────┐
│ Docker Container (plex-retention)                                │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ FastAPI (uvicorn :7878)                                   │   │
│  │                                                          │   │
│  │  /api/v1/auth       — session cookie auth                │   │
│  │  /api/v1/settings   — Plex connection + dashboard        │   │
│  │  /api/v1/libraries  — per-library retention config       │   │
│  │  /api/v1/runs       — run history + manual triggers      │   │
│  │  /api/v1/quarantine — quarantine management              │   │
│  │  /api/v1/exclusions — per-movie overrides                │   │
│  │  /health, /version  — system endpoints                   │   │
│  │  /*                 — React SPA (static files)           │   │
│  │                                                          │   │
│  │  APScheduler ─── per-library cron jobs                   │   │
│  │               └── daily quarantine purge                 │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  SQLite (/config/plex_retention.db)                             │
│  ├── app_settings    (Plex URL, token, global config)            │
│  ├── libraries       (per-library retention settings)           │
│  ├── runs            (run history)                               │
│  ├── run_items       (per-movie decision audit trail)            │
│  ├── exclusions      (manual never_delete / ignore_once / etc)  │
│  └── quarantine_items (files moved to quarantine)               │
└──────────────────────────────────────────────────────────────────┘

Volumes:
  /config      — SQLite DB, logs
  /quarantine  — files staged for delayed deletion
  /media/*     — mounted read-write only for configured libraries
```

## Retention Flow

```
Scheduler triggers (or admin clicks "Apply retention now")
  │
  ▼
RetentionService.run_all_libraries()
  │
  ├─ for each active Library:
  │    PlexService.get_library_items(watched_only=True)
  │      └─ PlexClient.get_library_items() → HTTP → Plex API
  │
  │    for each PlexMovieItem:
  │      ExclusionRepository.get_by_plex_id()
  │      core/retention.evaluate_item()   ← pure logic, no I/O
  │        checks: exclusion → watchlist → watched → viewedAt →
  │                retention_days → min_age_days → file_paths →
  │                allowed_paths
  │      decision → RunItem saved to DB
  │      if candidate + not dry_run:
  │        filesystem.move_to_quarantine()  OR  filesystem.delete_file()
  │        QuarantineItem saved to DB
  │
  └─ post: PlexService.trigger_library_scan() if configured

Daily: quarantine purge job deletes expired items permanently
```

## Key Safety Invariants

1. **No library is active by default.** Admin must explicitly enable per-library.
2. **Watchlist protection is on by default.** Checked before any other rule.
3. **Dry-run is on by default.** Files are never touched unless explicitly disabled.
4. **Allowed paths are required.** `is_path_allowed()` is the single chokepoint
   before any file operation. Empty `allowed_paths` blocks all operations.
5. **Quarantine before delete.** Permanent delete requires `permanent_delete_enabled=True`
   and `quarantine_enabled=False` — two separate settings to change.

## Backend Directory Layout

```
backend/
  app/
    main.py           — FastAPI app, routers, lifespan
    config.py         — Pydantic settings from env vars
    logging.py        — Logging setup
    api/routes/       — Thin HTTP handlers (validate → service → response)
    core/
      retention.py    — Pure retention decision logic (no I/O)
      filesystem.py   — Safe file move/delete operations
    models/           — SQLAlchemy ORM models
    schemas/          — Pydantic request/response schemas
    services/         — Business logic layer
    repositories/     — Database access layer
    db/
      session.py      — Async engine, session factory, init_db
      migrations/     — Alembic migrations
    workers/
      scheduler.py    — APScheduler setup and job management
    integrations/
      plex/client.py  — Plex HTTP API wrapper
    utils/
      paths.py        — Filesystem safety utilities
```

## Frontend Directory Layout

```
frontend/src/
  api/      — Axios API clients (one per resource)
  pages/    — Page components (DashboardPage, LibrariesPage, …)
  components/
    Layout.tsx         — Sidebar + main content shell
  lib/
    utils.ts           — formatBytes, formatDate, cn()
  types/
    api.ts             — TypeScript mirror of backend schemas
  styles/
    globals.css        — Tailwind base + component classes
```
