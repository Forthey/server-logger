import os
import threading
from typing import Callable, Coroutine

from watchdog.observers import Observer

from filesystem.directory_observer import DirectoryObserver
from logger import logger
from schemas import Directory
from schemas.agent import FileDumpDTO


class FileSystemObserver:
    def __init__(self, send_dump_func: Callable[[FileDumpDTO], Coroutine]):
        self.send_dump_func = send_dump_func
        self.observer = Observer()
        self.observer.start()
        self.lock = threading.Lock()

    def change_directories(self, directories: list[Directory]):
        self.observer.stop()
        self.observer.join()

        for directory in directories:
            if not os.path.isdir(f"logs/{directory.path}"):
                logger.warn(f"Directory {directory.path} not found")
                continue
            for settings in directory.settings.values():
                print(settings)
                event_handler = DirectoryObserver(self.lock, self.send_dump_func, directory, settings)
                self.observer.schedule(event_handler, f"logs/{directory.path}", recursive=True)
        try:
            self.observer.start()
        except FileNotFoundError as e:
            logger.error("Unexpected behaviour")
