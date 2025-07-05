import asyncio
from asyncio import Queue
from threading import Lock
from typing import Callable, Coroutine

from watchdog.events import PatternMatchingEventHandler, EVENT_TYPE_CLOSED_NO_WRITE, EVENT_TYPE_CLOSED

from filesystem.utils import get_file_dump
from logger import logger
from schemas import Settings
from schemas.agent import FileDumpDTO
from schemas.directory import DirectoryLight
from schemas.file import File


class DirectoryObserver(PatternMatchingEventHandler):
    def __init__(self, lock: Lock, send_dump_func: Callable[[FileDumpDTO], Coroutine], directory: DirectoryLight, settings: Settings, ignore_patterns=None):
        super().__init__(patterns=settings.file_extensions, ignore_patterns=ignore_patterns, ignore_directories=True)

        self.lock = lock
        self.send_dump_func = send_dump_func
        self.directory = directory
        self.settings = settings
        self.files = {}

    def __add_if_not_exists(self, path: str) -> File:
        if path not in self.files:
            self.files[path] = File(name=path, last_line=0)
        return self.files[path]

    def on_modified(self, event):
        if event.event_type == EVENT_TYPE_CLOSED_NO_WRITE or event.event_type == EVENT_TYPE_CLOSED:
            return
        logger.warn(f"Modified: {event.src_path}")

        file = self.__add_if_not_exists(event.src_path)
        begin_line = self.files[event.src_path].last_line + 1
        last_line, dump = get_file_dump(file.name, file.last_line)
        self.files[event.src_path].last_line = last_line

        if len(dump) == 0:
            return

        file_dump = FileDumpDTO(
            directory_id=self.directory.id,
            filename=file.name,
            begin_line_number=begin_line,
            dump=dump
        )

        # TODO придумать, как из другого потока делать асинхронный запрос
        with self.lock:
            asyncio.run_coroutine_threadsafe(
                self.send_dump_func(file_dump),
                loop=asyncio.get_event_loop()
            )

    def on_created(self, event):
        logger.info(f"Created: {event.src_path}")

        self.files[event.src_path] = self.__add_if_not_exists(event.src_path)

    def on_deleted(self, event):
        logger.info(f"Deleted: {event.src_path}")

        if event.src_path in self.files:
            del self.files[event.src_path]

    def on_moved(self, event):
        pass
