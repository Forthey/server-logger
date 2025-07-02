import logging
import os.path
import threading

from watchdog.observers import Observer
from websockets.sync.client import connect, ClientConnection

from filesystem.handler import LogsHandler
from schemas import Directory, Settings
from schemas.agent import SettingsAgent, SettingsAgentDTO, InitialRequestDTO


class SettingsReceiver:
    def __init__(self, url: str, secret_key: str, fake_ip: str):
        self.url = url
        self.secret_key = secret_key
        self.fake_ip = fake_ip
        self.directories: dict[int, Directory] = {}
        self.server_id = 0
        self.lock = threading.Lock()

    def __parse_new_settings(self, settings: SettingsAgent):
        if settings.operation in ["INSERT", "UPDATE"]:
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
                self.directories[settings.directory_id].settings[settings.id] = Settings(
                    id=settings.id,
                    keywords=settings.keywords,
                    file_extensions=settings.file_extensions
                )
        elif settings.operation == "DELETE":
            if settings.directory_id in self.directories and settings.id in self.directories[
                settings.directory_id].settings:
                del self.directories[settings.directory_id].settings[settings.id]
                if len(self.directories[settings.directory_id].settings) == 0:
                    del self.directories[settings.directory_id]

    def __handle_first_exchange(self, connection: ClientConnection):
        request = InitialRequestDTO(
            ip=self.fake_ip,
            secret_key=self.secret_key
        )
        connection.send(request.model_dump_json())
        message = connection.recv()

        settings_dto = SettingsAgentDTO.model_validate_json(message)

        self.server_id = settings_dto.server_id

        for settings in settings_dto.data:
            self.__parse_new_settings(settings)

    def __handle_other_exchange(self, connection: ClientConnection):
        message = connection.recv()
        settings = SettingsAgent.model_validate_json(message)
        self.__parse_new_settings(settings)

    def run(self):
        is_first_exchange = True
        connection: ClientConnection
        with connect(self.url) as connection:
            observer = Observer()
            observer.start()
            try:
                while True:
                    if is_first_exchange:
                        self.__handle_first_exchange(connection)
                        is_first_exchange = False
                    else:
                        self.__handle_other_exchange(connection)
                    if len(self.directories) != 0:
                        observer.stop()
                        observer.join()

                        observer = Observer()

                        for directory in self.directories.values():
                            if not os.path.isdir(f"logs/{directory.path}"):
                                logging.warn(f"Directory {directory.path} not found")
                                continue
                            for settings in directory.settings.values():
                                print(settings)
                                event_handler = LogsHandler(self.lock, connection, directory, settings)
                                observer.schedule(event_handler, f"logs/{directory.path}", recursive=True)

                        try:
                            observer.start()
                        except FileNotFoundError as e:
                            logging.error("Unexpected behaviour")
            except KeyboardInterrupt:
                observer.stop()
            observer.join()
