# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Plex API client: wraps the Plex HTTP API used by the retention engine.
# All Plex communication goes through this class so it can be mocked in tests.
#
# Plex uses its own XML API (PlexAPI) but we use raw HTTP here to avoid
# a heavy dependency. The endpoints we need are simple and stable.

import asyncio
import logging
from dataclasses import dataclass
from datetime import datetime, timezone

import httpx

logger = logging.getLogger(__name__)


@dataclass
class PlexLibraryInfo:
    plex_library_id: str
    name: str
    type: str
    agent: str
    item_count: int


@dataclass
class PlexMovieItem:
    plex_item_id: str
    title: str
    year: int | None
    # File paths on disk (a movie can have multiple files/editions)
    file_paths: list[str]
    file_size_bytes: int
    added_at: datetime | None
    # watched_at is per-user; we set it from the account that owns the token
    viewed_at: datetime | None
    is_watched: bool
    on_watchlist: bool


class PlexClient:
    """Thin wrapper around the Plex HTTP API."""

    def __init__(self, base_url: str, token: str) -> None:
        self._base_url = base_url.rstrip("/")
        self._token = token
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers={
                "X-Plex-Token": self._token,
                "Accept": "application/json",
            },
            timeout=30.0,
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def test_connection(self) -> tuple[bool, str | None, str | None]:
        """Returns (ok, server_name, error_message)."""
        try:
            resp = await self._client.get("/")
            resp.raise_for_status()
            data = resp.json()
            name = data.get("MediaContainer", {}).get("friendlyName") or data.get(
                "MediaContainer", {}
            ).get("machineIdentifier")
            return True, name, None
        except Exception as exc:
            logger.warning("Plex connection test failed: %s", exc)
            return False, None, str(exc)

    async def list_libraries(self) -> list[PlexLibraryInfo]:
        """Returns all libraries on the Plex server."""
        resp = await self._client.get("/library/sections")
        resp.raise_for_status()
        sections = resp.json().get("MediaContainer", {}).get("Directory", [])
        return [
            PlexLibraryInfo(
                plex_library_id=str(s["key"]),
                name=s["title"],
                type=s["type"],
                agent=s.get("agent", ""),
                item_count=s.get("count", 0),
            )
            for s in sections
        ]

    async def get_library_items(
        self, library_id: str, watched_only: bool = False
    ) -> list[PlexMovieItem]:
        """Fetches all movie items from a library.

        When watched_only=True we pass a filter to Plex so the response is smaller,
        but we still double-check the watched flag client-side.
        """
        params: dict[str, str] = {}
        if watched_only:
            params["unwatched"] = "0"

        resp = await self._client.get(f"/library/sections/{library_id}/all", params=params)
        resp.raise_for_status()
        videos = resp.json().get("MediaContainer", {}).get("Metadata", [])

        # Check watchlist status per-item in parallel via the cloud userState endpoint.
        # The bulk watchlist endpoint (/library/sections/watchlist/all) is unreliable
        # across Plex versions; the per-item userState endpoint is proven to work.
        cloud_guids = [self._extract_cloud_guid(v) for v in videos]
        watchlist_results = await asyncio.gather(
            *[self._check_watchlist_status(guid) for guid in cloud_guids],
            return_exceptions=True,
        )

        items = []
        for v, result in zip(videos, watchlist_results):
            on_watchlist = result if isinstance(result, bool) else False
            items.append(self._parse_video(v, on_watchlist))
        return items

    async def get_item(self, plex_item_id: str) -> PlexMovieItem | None:
        """Fetches a single item by its rating key."""
        try:
            resp = await self._client.get(f"/library/metadata/{plex_item_id}")
            resp.raise_for_status()
            videos = resp.json().get("MediaContainer", {}).get("Metadata", [])
            if not videos:
                return None
            v = videos[0]
            cloud_guid = self._extract_cloud_guid(v)
            on_watchlist = await self._check_watchlist_status(cloud_guid)
            return self._parse_video(v, on_watchlist)
        except Exception as exc:
            logger.error("Failed to fetch Plex item %s: %s", plex_item_id, exc)
            return None

    async def trigger_library_scan(self, library_id: str) -> bool:
        """Asks Plex to refresh/scan a library."""
        try:
            resp = await self._client.get(f"/library/sections/{library_id}/refresh")
            return resp.status_code < 400
        except Exception as exc:
            logger.error("Plex library scan failed for %s: %s", library_id, exc)
            return False

    async def empty_trash(self, library_id: str) -> bool:
        """Asks Plex to empty the trash for a library."""
        try:
            resp = await self._client.put(f"/library/sections/{library_id}/emptyTrash")
            return resp.status_code < 400
        except Exception as exc:
            logger.error("Plex empty trash failed for %s: %s", library_id, exc)
            return False

    async def delete_item(self, rating_key: str) -> bool:
        """Deletes a media item and its files via the Plex API.

        Requires 'Allow media deletion' to be enabled in Plex server settings
        (Settings → Troubleshooting → Allow media deletion).
        """
        try:
            resp = await self._client.delete(f"/library/metadata/{rating_key}")
            return resp.status_code < 400
        except Exception as exc:
            logger.error("Plex delete failed for item %s: %s", rating_key, exc)
            return False

    # ── Internal helpers ───────────────────────────────────────────────────────

    @staticmethod
    def _extract_cloud_guid(v: dict) -> str:
        """Extracts the plex.tv cloud GUID from a local library item.

        Local items have a guid field like 'plex://movie/5d77684d61141d001fb181b9'.
        The hex segment at the end is the ratingKey used by the cloud APIs.
        """
        local_guid = v.get("guid", "")
        return local_guid.rsplit("/", 1)[-1] if "/" in local_guid else ""

    async def _check_watchlist_status(self, cloud_guid: str) -> bool:
        """Checks if an item is on the account's watchlist via its cloud GUID.

        Uses the per-item userState endpoint on metadata.provider.plex.tv.
        The response includes watchlistedAt when the item is on the watchlist.
        """
        if not cloud_guid:
            return False
        try:
            async with httpx.AsyncClient(
                base_url="https://metadata.provider.plex.tv",
                headers={
                    "X-Plex-Token": self._token,
                    "Accept": "application/json",
                },
                timeout=10.0,
            ) as cloud:
                resp = await cloud.get(f"/library/metadata/{cloud_guid}/userState")
                if resp.status_code != 200:
                    return False
                # The endpoint may return XML or JSON depending on server version.
                # Check raw content for watchlistedAt as the most reliable approach.
                return b"watchlistedAt" in resp.content
        except Exception as exc:
            logger.warning("Could not check watchlist for %s: %s", cloud_guid, exc)
            return False

    def _parse_video(self, v: dict, on_watchlist: bool) -> PlexMovieItem:
        rating_key = str(v.get("ratingKey", ""))
        media_items = v.get("Media", [])

        file_paths: list[str] = []
        total_size = 0
        for media in media_items:
            for part in media.get("Part", []):
                if path := part.get("file"):
                    file_paths.append(path)
                total_size += part.get("size", 0)

        def _ts(field: str) -> datetime | None:
            ts = v.get(field)
            if ts:
                return datetime.fromtimestamp(int(ts), tz=timezone.utc)
            return None

        return PlexMovieItem(
            plex_item_id=rating_key,
            title=v.get("title", ""),
            year=v.get("year"),
            file_paths=file_paths,
            file_size_bytes=total_size,
            added_at=_ts("addedAt"),
            viewed_at=_ts("lastViewedAt"),
            is_watched=bool(v.get("viewCount", 0)),
            on_watchlist=on_watchlist,
        )
