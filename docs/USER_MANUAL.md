# Plex Retention Manager — User Manual

## Overview

Plex Retention Manager automatically removes watched movies from your Plex libraries
after a configurable retention period. Deletion goes through the **Plex API** — no
filesystem access or volume mounts are needed. Plex removes the metadata and the
physical file in one operation.

**Safe-by-default design:**

| Setting | Default |
|---------|---------|
| Dry-run | Enabled — nothing is deleted until you turn this off |
| Watchlist protection | Enabled — watchlisted movies are never touched |
| Active libraries | None — you must enable each library manually |

> **Prerequisite:** "Allow media deletion" must be enabled in your Plex server settings
> (Settings → Troubleshooting → Allow media deletion).

---

## 1. First Login

Open `http://<your-host>:7878` in a browser. Log in with the `ADMIN_PASSWORD` you
set in your `.env` file.

The session lasts 8 hours, after which you are redirected to the login page.

---

## 2. Connecting to Plex

Go to **Settings**.

| Field | Description |
|-------|-------------|
| Plex server URL | Full URL including port, e.g. `http://192.168.1.10:32400` |
| Plex token | Your Plex authentication token (see below) |

**How to find your Plex token:**
1. Open Plex Web and click any movie.
2. Click the three-dot menu → **Get Info** → **View XML**.
3. The browser URL bar will contain `X-Plex-Token=XXXX` as the last parameter — that is your token.

Click **Test connection** to verify. The server name appears if the connection succeeds.
Click **Save** to persist the settings.

---

## 3. Configuring Libraries

Go to **Libraries**. Every Plex movie library on your server is listed here.
Libraries without a local configuration are shown as inactive.

Click **Configure** next to a library to expand its settings panel.

### Per-library options

| Option | Default | Description |
|--------|---------|-------------|
| Retention enabled | Off | Master switch. A library is not touched unless this is on. |
| Retention days | 30 | Days after the last watched date before a movie becomes a candidate. Set to 0 to flag movies immediately after watching. |
| Minimum age (days) | 2 | A movie must have been in the library for at least this many days. Protects against accidental deletion of freshly imported items. |
| Dry-run mode | On | When on, the engine logs what *would* be deleted but does not call the Plex delete API. |
| Watchlist protection | On | Movies on your Plex watchlist are skipped even if past their retention period. |
| Plex scan after run | Scan | Whether to trigger a Plex library scan after deletion. |
| Run schedule | Daily (3:00 AM) | How often the retention engine runs for this library. |

### Run schedule options

| Label | Cron |
|-------|------|
| Every 6 hours | `0 */6 * * *` |
| Every 12 hours | `0 */12 * * *` |
| Daily (3:00 AM) | `0 3 * * *` |
| Weekly (Monday 3 AM) | `0 3 * * 1` |
| Custom | Enter any valid cron expression |

### Plex scan after run options

| Option | Behaviour |
|--------|-----------|
| Do nothing | No Plex action after deletion |
| Library scan | Triggers a Plex library refresh |
| Library scan + empty trash | Refreshes and empties Plex trash |

> **Note:** "Empty trash" is more aggressive — if a library directory is temporarily
> unavailable (e.g. a network mount issue), Plex may mass-remove metadata. Only enable
> it once the system has been running stably.

Click **Save** after configuring a library. The scheduler updates immediately.

---

## 4. How Retention Decisions Work

For each movie in an active library, the engine evaluates these checks in order.
The first matching rule determines the outcome.

```
1. Manual exclusion "Never delete"       →  protected
2. On Plex watchlist (protection on)     →  skipped
3. Not watched                           →  skipped
4. No viewedAt date available            →  skipped
5. Watched less than retention_days ago  →  skipped
6. In library less than min_age_days     →  skipped
7. Manual exclusion "Delete next scan"   →  candidate (bypasses retention period)
8. All checks passed                     →  candidate
```

**Candidates** are movies the engine would delete on the next real run.
In dry-run mode they are only recorded — the Plex API is not called.

---

## 5. Dashboard

The dashboard shows a live summary:

| Card | Description |
|------|-------------|
| Plex connection | Green = connected, red = unreachable |
| Active libraries | Number of libraries with retention enabled |
| Candidates (last run) | Movies flagged in the most recent run |
| Next run | When the next scheduled scan will fire |
| Last run | When the last retention scan completed |

### Apply retention button

Clicking **Apply retention** on the dashboard triggers an immediate run across all
active libraries using each library's own dry-run setting.

---

## 6. Candidates

Go to **Candidates** to see the results of the most recent run.

Each movie shows:
- Title, year, and file path
- File size
- Added date, watched date, retention expiry date
- Watchlist status
- Decision: `skipped`, `deleted`, `error`
- Reason (human-readable explanation)

### Skipped reason examples

| Reason | Meaning |
|--------|---------|
| `not watched` | Movie has no watched status in Plex |
| `watched 12 days ago (need 30)` | Still inside the retention window |
| `item is on watchlist` | Watchlist protection is active |
| `no viewedAt date` | Plex has no last-played timestamp for this item |
| `minimum age not reached` | Movie was added too recently |

### Per-movie exclusion buttons

| Button | Effect |
|--------|--------|
| **Never delete** | Permanently protects this movie from any retention action |
| **Ignore once** | Skips this movie in the next run only, then resets automatically |
| **Delete next scan** | Overrides the retention period — deletes on the next real run regardless of when it was watched |

---

## 7. Run History

Go to **Run History** for a log of every retention scan. The last 200 runs are kept.

Each run entry shows:
- Start and end time
- Trigger type: `scheduled` or `manual`
- Whether it was a dry run
- Status: `completed`, `running`, `failed`
- Counts: scanned, candidates, deleted, skipped, errors
- Bytes freed

Click a row to expand it and see the per-movie decision table for that run.

---

## 8. Workflow: First-time Setup

1. **Enable "Allow media deletion"** in Plex server settings (Settings → Troubleshooting).
2. **Set your Plex connection** in Settings and verify with Test connection.
3. **Go to Libraries**, click Configure on the library you want to manage,
   enable **Retention**, set retention days. Leave **dry-run on**.
4. Click **Apply retention** on the Dashboard (or wait for the scheduler).
5. Go to **Candidates** and review the list. Use **Never delete** on anything
   you want to permanently protect.
6. When you are satisfied, go back to **Libraries**, turn **dry-run off** and save.
7. The next scheduled run (or a manual **Apply retention**) will delete the candidates
   via the Plex API.

---

## 9. Workflow: Ongoing Use

- The scheduler runs automatically. Check **Dashboard** periodically for errors.
- Add movies to your **Plex watchlist** to protect them from retention.
- Use **Candidates** after each dry-run to review what will be affected next.
- Check **Run History** if you suspect a run failed or behaved unexpectedly.

---

## 10. Configuration Reference

All configuration is via environment variables (`.env` file or Docker Compose env section).

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | Yes | — | Random string used to sign session cookies. |
| `ADMIN_PASSWORD` | Yes | — | Password for the web UI. |
| `SESSION_TTL_SECONDS` | No | `28800` | Session lifetime in seconds (default: 8 hours). |
| `DATABASE_URL` | No | `sqlite+aiosqlite:////config/plex_retention.db` | SQLite path inside the container. |
| `PLEX_URL` | No | — | Plex server URL. Can also be set via the UI. |
| `PLEX_TOKEN` | No | — | Plex token. Can also be set via the UI. |
| `CONFIG_DIR` | No | `/config` | Directory for the database. |
| `TZ` | No | `UTC` | Container timezone, e.g. `Europe/Budapest`. |

---

## 11. Troubleshooting

**The web UI shows "Plex connection failed"**
- Verify the Plex URL is reachable from inside the container (use the NAS IP, not `localhost`,
  unless Plex runs in the same container).
- Confirm the token is valid.
- Check that port 32400 (or your custom port) is accessible from the container network.

**Movies are not appearing as candidates**
- Confirm the library has **Retention enabled** toggled on and saved.
- Check the **Reason** column on the Candidates page — it explains exactly why each
  movie is being skipped.
- Verify the movie is marked as watched in Plex.

**Deletion failed (error status in Run History)**
- Confirm "Allow media deletion" is enabled in Plex server settings.
- Check that the Plex token has sufficient permissions (it should be the server owner's token).

**The scheduler is not running**
- Check logs: `docker compose logs -f app`
- Verify the container is healthy: `docker inspect plex-retention | grep -A5 Health`
- Restart: `docker compose restart app`
