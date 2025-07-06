from sqlalchemy import select

from database.engine import async_session_factory
from database.queries import BasicQueries
from database.tables import DirectoryAuditLogORM


class DirectoryQueries:
    @staticmethod
    async def change_directory_status(directory_id: int, is_missing: bool):
        #TODO add logic when I change ORMs and database tables in main_service
        pass
