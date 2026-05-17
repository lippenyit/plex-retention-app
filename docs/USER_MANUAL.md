# Plex Retention Manager — User Manual

## Overview

Plex Retention Manager automatically removes watched movies from your Plex libraries
after a configurable retention period. Files are never deleted immediately — they move
through a quarantine stage first so you always have a chance to restore them.

**Safe-by-default design:**

| Setting | Default |
|---------|---------|
| Dry-run | Enabled — nothing is touched until you turn this off |
| Quarantine | Enabled — files are staged, not permanently deleted |
| Permanent delete | Disabled — requires explicit opt-in |
| Watchlist protection | Enabled — watchlisted movies are never touched |
| Active libraries | None — you must enable each library manually |

---

## 1. First Login

Open `http://<your-host>:7878` in a browser. Log in with the `ADMIN_PASSWORD` you
set in your `.env` file (default for local dev: `admin`).

The session lasts 8 hours. After that, you are redirected to the login page.

---

## 2. Connecting to Plex

Go to **Settings → Plex Connection**.

| Field | Description |
|-------|-------------|
| Plex server URL | Full URL including port, e.g. `http://192.168.1.10:32400` |
| Plex token | Your Plex authentication token (see below) |

**How to find your Plex token:**
1. Open Plex Web, play any item briefly, then pause it.
2. In the browser address bar you'll see `X-Plex-Token=XXXX` in the URL — that is your token.
   Alternatively, go to **Settings → Troubleshooting → Get Online Support** and copy the
   token from the support URL.

Click **Test connection** to verify. The server name will appear if the connection succeeds.

Click **Save** to persist the settings.

---

## 3. Configuring Libraries

Go to **Libraries**. The page lists every Plex movie library found on your server.
Libraries that have no local configuration yet are shown as inactive.

### Enabling a library

Click the **Settings** icon (⚙) next to a library to expand its configuration panel.
Toggle **Retention enabled** on.

### Per-library options

| Option | Default | Description |
|--------|---------|-------------|
| Retention enabled | Off | Master switch. Nothing happens to a library unless this is on. |
| Retention days | 30 | Days after the last watched date before a movie becomes a candidate. |
| Dry-run mode | On | When on, the engine only logs what *would* happen — no files are moved or deleted. |
| Quarantine mode | On | When on, files are moved to `/quarantine` instead of being deleted immediately. |
| Permanent delete | Off | When on (and quarantine is off), files are permanently deleted. Enable with caution. |
| Watchlist protection | On | Movies on the Plex watchlist are skipped even if they are past retention. |
| Minimum age (days) | 2 | A movie must have been in the library for at least this many days before it can be touched. Protects against accidental deletion of freshly imported items. |
| Run schedule | Daily | How often the retention engine runs for this library. |
| Plex scan after run | Scan | Whether to trigger a Plex library scan after files are moved/deleted. |
| Allowed paths | — | **Required for file operations.** Only files under these paths can ever be touched. |

### Setting allowed paths

Allowed paths are the most important safety control. The engine will refuse to touch any
file that is not under one of the configured paths, even if Plex says it belongs to a
managed library.

Enter one path per line (or pipe-separated), e.g.:

```
/media/4k_temp_movies
/media/downloaded_movies
```

A movie with a file at `/media/4k_temp_movies/Film (2023)/film.mkv` will be processed.
A movie at `/volume1/important/film.mkv` will be skipped with reason *outside allowed path*.

### Run schedule options

| Label | Cron |
|-------|------|
| Every 6 hours | `0 */6 * * *` |
| Every 12 hours | `0 */12 * * *` |
| Daily (default) | `0 3 * * *` |
| Weekly | `0 3 * * 0` |
| Custom | Enter any cron expression |

Click **Save** after configuring a library. The scheduler updates immediately.

---

## 4. How Retention Decisions Work

For each movie in an active library, the engine runs through these checks in order.
The first rule that matches determines the outcome.

```
1. Manual exclusion "Never delete"  →  protected
2. Manual exclusion "Delete next"   →  candidate (bypasses retention period check)
3. On Plex watchlist (and watchlist protection on)  →  skipped
4. Not watched  →  skipped
5. No viewedAt date available  →  skipped
6. Watched less than retention_days ago  →  skipped
7. In library less than minimum_age_days  →  skipped
8. No allowed paths configured  →  skipped
9. File not under any allowed path  →  skipped
10. All checks passed  →  candidate
```

**Candidates** are movies the engine would delete (or quarantine) on the next real run.
In dry-run mode they are only recorded — no files are touched.

---

## 5. Dashboard

The dashboard shows a live summary of the system:

| Card | Description |
|------|-------------|
| Plex connection | Green = connected, red = error |
| Active libraries | Libraries with retention enabled |
| Last run | When the last retention scan completed |
| Next run | When the next scheduled scan will run |
| Candidates | Movies flagged in the most recent run |
| Quarantine | Files currently staged for delayed deletion |
| Reclaimable space | Total size of quarantined files |

### Manual run buttons

| Button | What it does |
|--------|-------------|
| Dry-run now | Runs the engine in dry-run mode across all active libraries. Results appear in Candidates. |
| Apply retention now | Runs the engine with real file operations (requires confirmation). Only available when at least one library has dry-run mode disabled. |

---

## 6. Candidates

Go to **Candidates** to see the results of the most recent run.

Each movie shows:
- Title, year, Plex library
- File path and size
- Added date, watched date, retention expiry date
- Decision: `quarantined`, `deleted`, `skipped`, `protected`
- Reason (human-readable explanation)

### Skipped reason examples

| Reason | Meaning |
|--------|---------|
| `not watched` | Movie has no watched status in Plex |
| `watched 12 days ago (need 30)` | Inside the retention window |
| `item is on watchlist` | Watchlist protection active |
| `outside allowed path` | File is not under any allowed path |
| `no viewedAt date` | Plex has no last-played timestamp |
| `minimum age not reached` | Movie was added too recently |
| `no allowed paths configured` | Library has no allowed paths set |

### Quick exclusions

Each candidate has three action buttons:

| Button | Effect |
|--------|--------|
| **Never delete** | Permanently protects this movie from any retention action |
| **Ignore once** | Skips this movie in the next run, then resets |
| **Delete next scan** | Overrides the retention period — marks it for deletion on the next real run regardless of how recently it was watched |

---

## 7. Quarantine

Go to **Quarantine** to manage files that have been staged.

Quarantined files are kept for 7 days by default (`QUARANTINE_RETENTION_DAYS`).
After that, a daily job deletes them permanently.

### Restore a file

Click **Restore** next to any quarantine entry. The file is moved back to its
original path and the quarantine record is removed. You should then trigger a
Plex library scan manually (or wait for the next scheduled scan).

### Quarantine summary cards

| Card | Description |
|------|-------------|
| Files in quarantine | Total number of staged files |
| Total size | Disk space consumed by quarantined files |
| Expiring soon | Files that will be permanently deleted in the next 24 hours |

---

## 8. Run History

Go to **Run History** for a log of every retention scan.

Each run entry shows:
- Start and end time
- Trigger type: `scheduled`, `manual`, `dry_run_manual`
- Status: `completed`, `running`, `failed`
- Counts: scanned, quarantined, deleted, skipped, errors

Click a row to expand it and see the per-movie decision table for that run.

---

## 9. Managing Exclusions

Go to **Settings → Exclusions** to see and remove all active manual exclusions.

| Column | Description |
|--------|-------------|
| Title | Movie title |
| Library | Which Plex library it belongs to |
| Type | `never_delete`, `ignore_once`, or `delete_next` |
| Created | When the exclusion was set |

Click the trash icon to remove an exclusion. A `never_delete` exclusion must be
removed before the movie will be considered for retention again.

---

## 10. Workflow: First-time Setup

1. **Set Plex connection** in Settings and test it.
2. **Go to Libraries**, enable each library you want to manage, set retention days
   and allowed paths. Leave dry-run **on**.
3. Click **Dry-run now** on the Dashboard. Wait a few seconds, then go to **Candidates**.
4. Review the candidate list. Use **Never delete** on anything you want to protect permanently.
5. When you are satisfied with the results, go back to **Libraries**, turn **dry-run off**
   for each library you want to activate, and save.
6. Click **Apply retention now** (or let the scheduler run overnight).
7. Check **Quarantine** the next day. Restore anything that shouldn't have been moved.
   After 7 days, the quarantine is purged automatically.

---

## 11. Workflow: Ongoing Use

- The scheduler runs automatically. Check **Dashboard** periodically for errors.
- Add movies to your **Plex watchlist** to protect them from retention.
- Use **Candidates** after each dry-run to review what will be affected.
- Use **Quarantine** to restore accidental deletions before the 7-day window closes.
- Check **Run History** if you suspect a run failed or behaved unexpectedly.

---

## 12. Configuration Reference

All configuration is via environment variables (`.env` file or Docker Compose env section).

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | Yes | — | Random string used to sign session cookies. Change in production. |
| `ADMIN_PASSWORD` | Yes | — | Password for the web UI. |
| `SESSION_TTL_SECONDS` | No | `28800` | Session lifetime in seconds (8 hours). |
| `DATABASE_URL` | No | `sqlite+aiosqlite:////config/plex_retention.db` | SQLite path inside the container. |
| `PLEX_URL` | No | — | Plex server URL. Can also be set via the UI. |
| `PLEX_TOKEN` | No | — | Plex token. Can also be set via the UI. |
| `CONFIG_DIR` | No | `/config` | Directory for the database and logs. |
| `QUARANTINE_DIR` | No | `/quarantine` | Directory where quarantined files are staged. |

---

## 13. Troubleshooting

**The web UI shows "Plex connection failed"**
- Verify the Plex URL is reachable from inside the container (not `localhost` unless
  Plex runs in the same container).
- Confirm the token is valid and not expired.
- Check that port 32400 (or your custom port) is accessible from the container network.

**Movies are not appearing as candidates**
- Confirm the library has **Retention enabled** toggled on and is saved.
- Confirm **Allowed paths** are set and match the actual file paths shown in Plex.
- Run **Dry-run now** and check the **Candidates** page — the reason column will
  tell you exactly why each movie is being skipped.

**A movie was moved to quarantine by mistake**
- Go to **Quarantine** and click **Restore**. The file goes back to its original path.
- You have 7 days before the quarantine is purged permanently.

**The scheduler is not running**
- Check `docker compose logs app` for APScheduler startup errors.
- Verify the container is healthy: `docker inspect plex-retention | grep Health`.
- Restart the container: `docker compose restart app`.

**I want to delete files immediately without quarantine**
- In the library settings, turn **Quarantine mode off** and **Permanent delete on**.
  Both settings must be changed. This is intentionally a two-step opt-in.
- This is irreversible — there is no restore for permanently deleted files.
