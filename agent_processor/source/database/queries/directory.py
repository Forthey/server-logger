from database.queries import BasicQueries
from database.tables import DirectoryORM
from new_types import DirectoryStatusEnum


class DirectoryQueries:
    @staticmethod
    async def change_directory_status(directory_id: int, is_missing: bool):
        new_status = DirectoryStatusEnum.MISSING if is_missing else DirectoryStatusEnum.AVAILABLE
        await BasicQueries.update(
            DirectoryORM, DirectoryORM.id,
            DirectoryORM.id == directory_id,
            status=new_status,
        )
