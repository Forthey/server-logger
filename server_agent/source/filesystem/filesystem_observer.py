import asyncio
import os
import threading
from typing import Callable, Coroutine

from watchdog.observers import Observer

from filesystem.directory_observer import DirectoryObserver
from logger import logger
from schemas import Directory, DirectoryLight
from schemas.agent import FileDumpDTO


class FileSystemObserver:
    def __init__(self, send_dump_func: Callable[[FileDumpDTO], Coroutine],
                 notify_directory_status_func: Callable[[int, bool], Coroutine]):
        self.send_dump_func = send_dump_func
        self.notify_directory_status_func = notify_directory_status_func
        if os.path.exists("logs") and os.path.isdir("logs"):
            self.root_dir_path = "logs"
        else:
            self.root_dir_path = "/"

        self.observer = Observer()
        self.observer.start()
        self.lock = threading.Lock()

    def change_directories(self, directories: list[Directory]):
        if self.observer.is_alive():
            self.observer.stop()
            self.observer.join()

        self.observer = Observer()

        for directory in directories:
            if not os.path.isdir(f"logs/{directory.path}"):
                logger.warn(f"Directory {directory.path} not found")

                asyncio.run_coroutine_threadsafe(
                    self.notify_directory_status_func(directory.id, True),
                    asyncio.get_event_loop()
                )
                continue

            asyncio.run_coroutine_threadsafe(
                self.notify_directory_status_func(directory.id, False),
                asyncio.get_event_loop()
            )

            for settings in directory.settings.values():
                logger.info(
                    f"Observing directory {directory.path}, "
                    f"searching in files {settings.file_extensions} for keywords {settings.keywords}"
                )
                path = f"logs/{directory.path}"
                event_handler = DirectoryObserver(self.lock, asyncio.get_event_loop(),
                                                  self.send_dump_func, directory, settings)
                self.observer.schedule(event_handler, path, recursive=True)
        try:
            self.observer.start()
        except FileNotFoundError as e:
            logger.error(f"Unexpected behaviour: {e}")
