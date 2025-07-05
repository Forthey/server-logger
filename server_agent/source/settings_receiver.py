import asyncio

from grpc.aio import insecure_channel, Channel

import grpc_files.agents_pb2_grpc as agents_grpc
import grpc_files.agents_pb2 as pb
from filesystem.filesystem_observer import FileSystemObserver
from logger import logger
from schemas import Directory, Settings, DirectoryLight
from schemas.agent import SettingsAgent, FileDumpDTO


class SettingsReceiver:
    def __init__(self, url: str, secret_key: str, fake_ip: str):
        self.channel: Channel | None = None
        self.url = url
        self.secret_key = secret_key
        self.fake_ip = fake_ip
        self.directories: dict[int, Directory] = {}
        self.server_id = 0
        self.async_lock = asyncio.Lock()
        self.files_observer = FileSystemObserver(self.send_file_dump, self.notify_directory_missing)

    def __parse_new_settings(self, settings_list: list[SettingsAgent]):
        self.directories = {}

        for settings in settings_list:
            if settings.directory_id not in self.directories:
                self.directories[settings.directory_id] = Directory(
                    id=settings.directory_id,
                    path=settings.directory_path,
                    settings={settings.id: Settings(
                        id=settings.id,
                        keywords=settings.keywords,
                        file_extensions=settings.file_extensions,
                    )}
                )
            else:
                if self.directories[settings.directory_id].path != settings.directory_path:
                    self.directories[settings.directory_id].path = settings.directory_path
                self.directories[settings.directory_id].settings[settings.id] = Settings(
                    id=settings.id,
                    keywords=settings.keywords,
                    file_extensions=settings.file_extensions
                )
        with self.async_lock:
            self.files_observer.change_directories(list(self.directories.values()))

    def __rename_directory(self, directory: DirectoryLight):
        if directory.id not in self.directories:
            return
        self.directories[directory.id].path = directory.path
        with self.async_lock:
            self.files_observer.change_directories(list(self.directories.values()))

    async def __declare_existence(self):
        stub = agents_grpc.AgentsStub(self.channel)

        response: pb.DeclareExistenceResponse = await stub.DeclareExistence(pb.DeclareExistenceRequest(
            secret_key=self.secret_key,
            fake_ip=self.fake_ip
        ))

        if not response.access_granted:
            logger.error(f"Cannot connect to {self.url}: access denied")
            raise KeyboardInterrupt

    async def __add_settings_subscribe(self):
        stub = agents_grpc.AgentsStub(self.channel)

        response: pb.SettingsList
        async for response in stub.AddSettingsSubscribe(pb.SettingsSubscribeRequest()):
            settings_list = [SettingsAgent.model_validate(_, from_attributes=True) for _ in response.settings]
            self.__parse_new_settings(settings_list)

    async def __rename_directory_subscribe(self):
        stub = agents_grpc.AgentsStub(self.channel)

        response: pb.Directory
        async for response in stub.RenameDirectorySubcribe(pb.DirectoriesSubscribeRequest()):
            directory = DirectoryLight.model_validate(response, from_attributes=True)
            self.__rename_directory(directory)

    async def send_file_dump(self, dump: FileDumpDTO):
        stub = agents_grpc.AgentsStub(self.channel)

        await stub.SendFileDump(pb.FileDump(**dump.model_dump()))

    async def notify_directory_missing(self, directory: DirectoryLight):
        stub = agents_grpc.AgentsStub(self.channel)

        await stub.NotifyDirectoryMissing(pb.Directory(**directory.model_dump()))

    async def run(self):
        async with insecure_channel(self.url) as self.channel:
            await self.__declare_existence()
            await asyncio.gather(
                self.__rename_directory_subscribe(),
                self.__add_settings_subscribe()
            )
