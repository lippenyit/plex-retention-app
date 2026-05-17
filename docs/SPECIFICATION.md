# Plex Retention Manager – Specification

This project is specified as a **Plex Retention Manager** container: a standalone service
that reads Plex libraries via the Plex API, identifies movies eligible for deletion based
on configurable rules, and removes them safely.

## Overview

The purpose of the system is to automatically remove movies from designated Plex libraries
once the user has watched them and a configured retention period has elapsed since viewing.

The system must only operate on libraries explicitly selected by the administrator. No library
should be active by default — each library must be opted in individually through the admin UI.

The deletion logic is based on Plex watched status. A movie may only become a deletion
candidate if it is marked as watched in Plex. The retention period starts from the actual
viewing date, not the date the item was added — that is, the Plex `viewedAt` / last played
date field. The default retention period is **30 days**, configurable per library (e.g. 14 days
for a "4K Temp Movies" library, 60 days for a "Downloaded Movies" library).

An important rule: **movies on the Plex watchlist must never be deleted.** If a movie appears
on the watchlist, it is treated as protected for retention purposes, even if it is watched and
the retention period has expired. This rule is a global safety constraint, always active by
default; it may only be disabled via a clearly marked advanced/dangerous setting.

The system should also consider the item's added date as a secondary safety condition. A
configurable minimum age window (default: 2 days) prevents recently-added content from being
deleted due to an incorrect Plex status, an imported watched state, or a migration.

## Admin UI

The container exposes a web admin interface, accessible on the local network at
`http://nas-ip:port`, optionally behind a reverse proxy with HTTPS.

The Settings page provides a Plex connection section where the following can be configured:

```
Plex server URL
Plex token
Test connection
Current Plex server name
List of available Plex libraries
```

The Libraries page lists every Plex library in its own row, showing the library name, type,
Plex ID, item count, and whether retention is active. Per-library settings include:

```
Retention enabled / disabled
Retention days after watched
  Default: 30 days
Dry-run mode
Watchlist protection
Minimum age since added
Run frequency
```

Run frequency is configurable per library via a simple selector:

```
Every 6 hours
Every 12 hours
Daily
Weekly
Custom cron expression
```

Default run frequency: **once per day.**

Manual run buttons are also available:

```
Dry-run now
Apply retention now
```

"Dry-run now" only lists what would be deleted. "Apply retention now" is only available when
dry-run mode is disabled for the given library, or when the admin explicitly confirms the action.

## Deletion Rules

A movie is eligible for deletion only when all of the following conditions are met:

```
The movie belongs to a Plex movie library with active retention.
The movie is in watched status.
A known last-viewed date exists.
At least the configured retention period has elapsed since the last view.
The movie is not on the watchlist.
The movie does not have a protected / pinned / excluded status.
The movie has not been added too recently (if a minimum added-age limit is active).
```

The watchlist protection is especially important: if a movie is on the watchlist, the system
leaves it untouched regardless of its watched status, and logs:

```
Skipped: item is on watchlist
```

A manual exclusion list is also required. From the admin UI it must be possible to mark
individual movies as:

```
Never delete
Ignore once
Delete after next scan
```

The `Never delete` state must be stored in the internal database rather than written back
into Plex metadata.

## Safe Deletion Model

By default the system should not delete files immediately and permanently. The recommended
default configuration:

```
Dry-run:          enabled
Permanent delete: disabled
```

## Admin Dashboard

The main page shows an overview dashboard:

```
Plex connection status
Number of active retention libraries
Last run time
Next run time
Number of movies flagged in dry-run mode
Expected storage to be freed
Last errors
```

A separate **Candidates** view shows which movies are currently eligible for deletion:

```
Movie title
Year
Plex library
File path
File size
Added at
Viewed at
Retention expiry date
Watchlist status
Decision: candidate / skipped / protected / error
Reason
```

The reason field is important — it is not enough to say "not deleting"; the system must
show *why*. Examples:

```
Skipped: not watched
Skipped: watched only 12 days ago
Skipped: on watchlist
Skipped: no viewedAt date
Skipped: library retention disabled
```

## User and Watched State

The system must account for the fact that Plex watched status is user-dependent. The admin UI
should allow configuration of which Plex user's state governs deletion decisions.

Possible modes:

```
Owner user's watched state
A selected Plex user's watched state
Any of the selected users has watched
All of the selected users have watched
```

The default is the owner / token user's watched state. For family use, "all selected users
have watched" is the safer choice.

For watchlist checking, the default is the watchlist of the user associated with the token.
In advanced mode, multiple users' watchlists can be considered: if the movie appears on any
selected user's watchlist, it must not be deleted.

## Run Logging

Every run produces a detailed log entry containing:

```
Run start and end time
Libraries processed
Number of movies scanned
Number of movies flagged for deletion
Number of movies skipped, broken down by reason
Files deleted
Plex scan / empty trash operation results
Errors
```

The admin UI includes a **Run History** page where previous runs can be reviewed.

## Plex Refresh After Deletion

After deleting a file, the system can optionally trigger a Plex library scan. This is
configurable per library:

```
Do nothing
Library scan after deletion
Library scan + empty trash
```

Recommended defaults:

```
Library scan after deletion: enabled
Empty trash automatically:   disabled
```

The `empty trash` option is riskier: if a library directory temporarily disappears due to a
network or mount issue, Plex could mass-delete metadata. Enable it only once the system is
known to be stable.

## Configuration Storage

The container's configuration is stored in a dedicated config directory:

```
/config
```

Contents:

```
settings database
run history
manual exclusions
application logs
```

## Default Settings

Recommended default profile:

```
Retention days after watched: 30
Run frequency:                daily
Dry-run:                      enabled
Watchlist protection:         enabled
Minimum added age:            2 days
Auto Plex scan:               enabled
Auto empty trash:             disabled
Active libraries:             none selected by default
```

## Example Scenario

A movie is added to the "4K Temp Movies" library on May 1st. You watch it on May 5th.
With a 30-day retention period and no watchlist entry, it becomes eligible for deletion after
June 4th.

If the same movie is on the watchlist, the system logs:

```
Skipped: item is on watchlist
```

and does not touch it, even if it was watched long ago.

The goal is that deletion is not a blind, seemingly-smart automation, but an explainable,
per-library-controllable process with a clear audit trail.
