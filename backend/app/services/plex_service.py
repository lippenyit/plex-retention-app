# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# PlexService: manages the Plex connection and provides library/item data
# to the rest of the application.
# The Plex URL and token can be set via the admin UI and are persisted in the
# settings DB. On startup, env-var values are used as fallback defaults.

import logging

from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import settings as app_settings
from backend.app.integrations.plex.client import PlexClient, PlexLibraryInfo, PlexMovieItem
from backend.app.repositories.settings_repo import SettingsRepository

logger = logging.getLogger(__name__)

SETTINGS_KEY_PLEX_URL = "plex_url"
SETTINGS_KEY_PLEX_TOKEN = "plex_token"
SETTINGS_KEY_PLEX_SERVER_NAME = "plex_server_name"


class PlexService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._settings_repo = SettingsRepository(db)

    async def _get_client(self) -> PlexClient | None:
        url = await self._settings_repo.get(SETTINGS_KEY_PLEX_URL) or app_settings.plex_url
        token = await self._settings_repo.get(SETTINGS_KEY_PLEX_TOKEN) or app_settings.plex_token
        if not url or not token:
            return None
        return PlexClient(base_url=url, token=token)

    async def test_connection(self, url: str, token: str) -> tuple[bool, str | None, str | None]:
        """Tests a Plex connection with the provided credentials."""
        client = PlexClient(base_url=url, token=token)
        try:
            return await client.test_connection()
        finally:
            await client.close()

    async def save_connection(self, url: str, token: str) -> None:
        """Persists Plex connection settings to the database."""
        await self._settings_repo.set(SETTINGS_KEY_PLEX_URL, url)
        await self._settings_repo.set(SETTINGS_KEY_PLEX_TOKEN, token)
        # Cache server name for dashboard display
        ok, name, _ = await self.test_connection(url, token)
        if ok and name:
            await self._settings_repo.set(SETTINGS_KEY_PLEX_SERVER_NAME, name)

    async def get_connection_status(self) -> tuple[bool, str | None]:
        """Returns (connected, server_name). Performs a live check."""
        client = await self._get_client()
        if client is None:
            return False, None
        try:
            ok, name, _ = await client.test_connection()
            return ok, name
        finally:
            await client.close()

    async def list_libraries(self) -> list[PlexLibraryInfo]:
        client = await self._get_client()
        if client is None:
            return []
        try:
            return await client.list_libraries()
        finally:
            await client.close()

    async def get_library_items(
        self, library_id: str, watched_only: bool = True
    ) -> list[PlexMovieItem]:
        client = await self._get_client()
        if client is None:
            return []
        try:
            return await client.get_library_items(library_id, watched_only=watched_only)
        finally:
            await client.close()

    async def trigger_library_scan(self, library_id: str) -> bool:
        client = await self._get_client()
        if client is None:
            return False
        try:
            return await client.trigger_library_scan(library_id)
        finally:
            await client.close()

    async def empty_trash(self, library_id: str) -> bool:
        client = await self._get_client()
        if client is None:
            return False
        try:
            return await client.empty_trash(library_id)
        finally:
            await client.close()

    async def delete_item(self, rating_key: str) -> bool:
        client = await self._get_client()
        if client is None:
            return False
        try:
            return await client.delete_item(rating_key)
        finally:
            await client.close()
