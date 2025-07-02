import asyncio
import logging

from config import settings
from database.queries import SettingsQueries
from schemas import SettingsAuditLog, SettingsAgentDTO
from ws_conn_handler import WebSocketConnectionsHandler


class SettingsAuditLogFetcher:
    def __init__(self):
        self.current_last_id = 0

    async def fetch_settings_audit(self, handler: WebSocketConnectionsHandler):
        while True:
            try:
                settings_audit_dump: list[SettingsAuditLog] = await SettingsQueries.get_audit_log_dump(self.current_last_id)

                if len(settings_audit_dump) > 0:
                    self.current_last_id = settings_audit_dump[-1].id

                for settings_audit_log in settings_audit_dump:
                    new_settings = await SettingsQueries.get_settings(settings_audit_log.settings_id)
                    if new_settings is None:
                        continue

                    data = SettingsAgentDTO(
                        id=new_settings.id,
                        directory_id=new_settings.directory_id,
                        directory_path=new_settings.directory.path,
                        keywords=new_settings.keywords,
                        file_extensions=new_settings.file_extensions,
                        operation=settings_audit_log.operation,
                    )

                    await handler.send_message(new_settings.directory.server_id, data.model_dump_json())
            except Exception as e:
                logging.error(e)
            await asyncio.sleep(settings.audit_fetch_interval_seconds)
