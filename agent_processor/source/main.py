import asyncio
import logging

from config import settings
from models.fetch_settings_audit import SettingsAuditLogFetcher
from ws_conn_handler import WebSocketConnectionsHandler


logging.basicConfig(level=logging.INFO)

async def main():
    handler = WebSocketConnectionsHandler()
    settings_audit_fetcher = SettingsAuditLogFetcher()

    asyncio.create_task(settings_audit_fetcher.fetch_settings_audit(handler))
    await handler.run(settings.port)

if __name__ == "__main__":
    asyncio.run(main())
