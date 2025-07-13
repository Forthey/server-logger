import asyncio
import os
import threading
from pathlib import Path
from typing import Callable, Coroutine

from watchdog.observers import Observer

from config import settings
from filesystem.directory_observer import DirectoryObserver
from logger import logger
from schemas import Directory, DirectoryLight
from schemas.agent import FileDumpDTO


class FileSystemObserver:
    def __init__(self, send_dump_func: Callable[[FileDumpDTO], Coroutine],
                 notify_directory_status_func: Callable[[int, bool], Coroutine]):
        self.send_dump_func = send_dump_func
        self.notify_directory_status_func = notify_directory_status_func
        if not os.path.isdir(settings.logs_root_dir):
            logger.error(f"Cannot find root logs directory {settings.logs_root_dir}")
            raise KeyboardInterrupt
        self.root_dir_path = settings.logs_root_dir

        self.observer = Observer()
        self.observer.start()
        self.lock = threading.Lock()

        self.directories: dict[int, (Directory, bool)] = {}
        self.is_first_call = True

    async def __monitor_directory_states(self):
        while True:
            something_changed = False
            for dir_id, directory in self.directories.items():
                dir_missing = not os.path.isdir(f"{self.root_dir_path}/{directory[0].path}")
                is_missing = directory[1]
                if is_missing != dir_missing:
                    self.directories[dir_id] = (directory[0], dir_missing)
                    asyncio.create_task(self.notify_directory_status_func(directory[0].id, dir_missing))
                    something_changed = True

            if something_changed:
                self.change_directories(list(map(lambda el: el[0], self.directories.values())))
            await asyncio.sleep(10)

    def change_directories(self, directories: list[Directory]):
        if self.is_first_call:
            asyncio.create_task(
                self.__monitor_directory_states()
            )
            self.is_first_call = False

        if self.observer.is_alive():
            self.observer.stop()
            self.observer.join()

        self.observer = Observer()

        for directory in directories:
            directory_full_path = Path(f"{self.root_dir_path}/{directory.path}")
            if not os.path.isdir(directory_full_path):
                logger.warn(f"Directory {directory_full_path} not found")

                asyncio.run_coroutine_threadsafe(
                    self.notify_directory_status_func(directory.id, True),
                    asyncio.get_event_loop()
                )
                self.directories[directory.id] = (directory, True)
                continue

            asyncio.run_coroutine_threadsafe(
                self.notify_directory_status_func(directory.id, False),
                asyncio.get_event_loop()
            )
            self.directories[directory.id] = (directory, False)

            all_patterns: set[str] = set()
            for settings in directory.settings.values():
                logger.info(
                    f"Observing directory {directory_full_path}, "
                    f"searching in files {settings.file_extensions} for keywords {settings.keywords}"
                )
                [all_patterns.add(extension) for extension in settings.file_extensions]

            event_handler = DirectoryObserver(self.lock, asyncio.get_event_loop(),
                                              self.send_dump_func, directory, list(all_patterns))
            self.observer.schedule(event_handler, directory_full_path, recursive=True)
        try:
            self.observer.start()
        except FileNotFoundError as e:
            logger.error(f"Unexpected behaviour: {e}")
