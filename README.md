# Plex Retention Manager

Automated watched-movie lifecycle management for Plex. Scans configured libraries,
identifies movies that have been watched longer than the retention period, and
deletes them via the Plex API — with full audit trail and a web admin UI.

No filesystem access or volume mounts required: deletion goes through the Plex API
(`DELETE /library/metadata/{ratingKey}`), which removes both the metadata and the
physical files. Requires **Allow media deletion** to be enabled in Plex server
settings (Settings → Troubleshooting).

## Features

- Per-library retention rules: days after watched, minimum age, dry-run mode
- Watchlist protection: items on your Plex watchlist are never deleted
- Manual per-movie exclusions: Never delete / Ignore once / Delete next scan
- Configurable cron schedule per library (presets or custom expression)
- Plex library scan + empty trash after deletion (configurable)
- Detailed run history with per-movie decision and reason (last 200 runs kept)
- Web admin UI: Dashboard, Libraries, Candidates, Run History, Settings
- Simple password-based authentication

## Technology Stack

| Layer      | Technology                                        |
|------------|---------------------------------------------------|
| Backend    | Python 3.12, FastAPI, SQLAlchemy (async), SQLite  |
| Scheduler  | APScheduler                                       |
| Frontend   | React 18, TypeScript, Vite, TanStack Query        |
| Styling    | Tailwind CSS                                      |
| Deployment | Docker, Docker Compose                            |

## Quick Start

**Prerequisites:** Docker + Docker Compose

```bash
# 1. Copy env file and fill in the required values
cp .env.example .env

# 2. Build and start
docker compose up -d --build

# 3. Open http://localhost:7878 and log in with your ADMIN_PASSWORD
```

The Plex URL and token can be set either in `.env` or later via the Settings page in the UI.

## Configuration

All configuration is via environment variables. See [`.env.example`](.env.example) for the full list.

| Variable             | Description                               | Required |
|----------------------|-------------------------------------------|----------|
| `SECRET_KEY`         | Random secret for session signing         | Yes      |
| `ADMIN_PASSWORD`     | Password for the admin UI                 | Yes      |
| `PLEX_URL`           | Plex server URL (settable via UI too)     | No       |
| `PLEX_TOKEN`         | Plex token (settable via UI too)          | No       |
| `SESSION_TTL_SECONDS`| Session lifetime in seconds (default 8h)  | No       |
| `TZ`                 | Container timezone (e.g. `Europe/Budapest`)| No      |

Data is persisted in a named Docker volume (`plex_retention_config`). No media
volume mounts are needed — all file operations go through the Plex API.

## Deployment on Synology / NAS

Export the image and load it on the target machine:

```bash
# Build and save the image
docker compose build
docker save plex-retention-app | gzip > plex-retention.tar.gz

# On the target machine / Synology Container Manager:
# 1. Import plex-retention.tar.gz as a new image
# 2. Create a container with the environment variables from .env.example
# 3. Map port 7878
```

## Plex Setup Requirements

1. **Allow media deletion**: Plex Settings → Troubleshooting → Allow media deletion ✓
2. **Plex Token**: click any movie → three dots menu → Get Info → View XML →
   the `X-Plex-Token` value appears as the last parameter in the browser URL bar

## Running Tests

```bash
cd backend
pip install -e ".[dev]"
pytest
```

## Documentation

| Document | Contents |
|----------|----------|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System architecture, component map |
| [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)   | Development guidelines, tech stack |
| [CHANGELOG.md](CHANGELOG.md)                  | Version history                    |

## Known Limitations

- Single-user auth only (one shared admin password).
- Watched state uses the Plex token owner's account. Multi-user watched state
  is not yet supported.
- Alembic migrations are configured but no versioned migration scripts are
  included; `init_db()` creates tables directly on first run.
