import time
from datetime import datetime
from time import sleep

from watchdog.observers import Observer

from filesystem.handler import LogsHandler
from config import settings
from schemas import Directory, Settings


def start_observing():
    observer = Observer()
    observer.start()

    try:
        while True:
            # TODO запрос к main и получение настроек
            new_settings: list[Directory] = [
                Directory(
                    id=1,
                    path="a",
                    settings=[
                        Settings(
                            id=1,
                            keywords=[],
                            file_extensions=["*.txt"],
                            created_at=datetime.now()
                        )
                    ]
                )
            ]

            if len(new_settings) != 0:
                observer.stop()
                observer.join()

                observer = Observer()

                for directory in new_settings:
                    for dir_settings in directory.settings:
                        event_handler = LogsHandler(dir_settings)
                        observer.schedule(event_handler, f"logs/{directory.path}", recursive=True)

                try:
                    observer.start()
                except FileNotFoundError as e:
                    # TODO нормально проверять отсутствие директории
                    print("Some of the required directories are missing")
            sleep(settings.ping_interval_seconds)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
