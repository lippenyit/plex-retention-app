# Plex Retention Manager

Automated watched-movie lifecycle management for Plex. Scans configured libraries,
identifies movies that have been watched longer than the retention period, and
safely moves them to quarantine (or deletes them) — with full audit trail and
a web admin UI.

## Main Features

- Per-library retention rules (days after watched, dry-run, quarantine, watchlist protection)
- Watchlist protection: items on the Plex watchlist are never touched
- Quarantine mode: files are staged for a grace period before permanent deletion
- Manual per-movie exclusions: Never delete / Ignore once / Delete after next scan
- Configurable cron schedule per library (default: daily)
- Detailed run history with per-movie decision + reason
- Web admin UI: Dashboard, Libraries, Candidates, Quarantine, Run History, Settings
- Simple password-based authentication

## Technology Stack

| Layer      | Technology                                         |
|------------|-----------------------------------------------------|
| Backend    | Python 3.12, FastAPI, SQLAlchemy (async), SQLite   |
| Scheduler  | APScheduler                                         |
| Frontend   | React 18, TypeScript, Vite, TanStack Query         |
| Styling    | Tailwind CSS + shadcn-style component classes      |
| Deployment | Docker, Docker Compose                              |

## Local Development Setup

**Prerequisites:** Docker + Docker Compose, Node.js 20, Python 3.12

```bash
# 1. Copy env file and fill in values
cp .env.example .env
# Edit .env: set SECRET_KEY, ADMIN_PASSWORD (other values optional for dev)

# 2. Start with Docker Compose (uses docker-compose.override.yml automatically)
docker compose up --build

# 3. The app is available at http://localhost:7878
#    Login with the ADMIN_PASSWORD you set in .env
```

**Running backend only (for development without Docker):**

```bash
cd backend
pip install -e ".[dev]"
# Set env vars or create a .env file
SECRET_KEY=dev ADMIN_PASSWORD=admin uvicorn backend.app.main:app --reload --port 7878
```

**Running frontend dev server:**

```bash
cd frontend
npm install
npm run dev   # http://localhost:5173, proxies /api to http://localhost:7878
```

## Configuration

All configuration comes from environment variables. See [`.env.example`](.env.example) for the
full list. The most important ones:

| Variable          | Description                              | Required |
|-------------------|------------------------------------------|----------|
| `SECRET_KEY`      | Random secret for session signing         | Yes      |
| `ADMIN_PASSWORD`  | Password for the admin UI                 | Yes      |
| `PLEX_URL`        | Plex server URL (can also be set via UI)  | No       |
| `PLEX_TOKEN`      | Plex token (can also be set via UI)       | No       |

**Volume mounts** (docker-compose.yml):

```yaml
volumes:
  - plex_retention_config:/config          # SQLite DB, logs
  - plex_retention_quarantine:/quarantine  # Quarantine staging
  # Add your media libraries here:
  # - /volume1/video/4k_temp_movies:/media/4k_temp_movies
```

After mounting media volumes, configure the **Allowed paths** in the admin UI
for each library. The retention engine will refuse to touch any file outside
these paths.

## How to Run Tests

```bash
cd backend
pip install -e ".[dev]"
pytest
```

## How to Build and Deploy

```bash
# Build the production image (bundles frontend + backend)
docker compose build

# Run in production
docker compose up -d

# View logs
docker compose logs -f app
```

## Documentation

| Document                              | Contents                                     |
|---------------------------------------|----------------------------------------------|
| [docs/SPECIFICATION.md](docs/SPECIFICATION.md) | Full feature specification (Hungarian) |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)   | System architecture, component map    |
| [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)     | Development guidelines, tech stack    |
| [CHANGELOG.md](CHANGELOG.md)                    | Version history                       |

## Known Limitations

- Single-user auth only (one shared admin password).
- Multi-user Plex watched state (any/all selected users) is modelled in the DB
  but the Plex API calls currently use the token owner's state only. Full
  multi-user support requires additional Plex API work.
- Alembic migrations are configured but no initial migration script is included
  yet; `init_db()` creates tables directly on first run.

## Important Note for AI Agents

Before making any changes, read:

```
docs/SPECIFICATION.md
docs/DEVELOPMENT.md
docs/ARCHITECTURE.md
```

Source of truth priority: explicit user instruction → docs/ → code → guidelines.
