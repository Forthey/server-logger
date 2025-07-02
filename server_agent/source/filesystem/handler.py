import logging

from watchdog.events import PatternMatchingEventHandler, EVENT_TYPE_CLOSED_NO_WRITE, EVENT_TYPE_CLOSED

from filesystem.utils import get_file_dump
from schemas import Settings
from schemas.file import File


class LogsHandler(PatternMatchingEventHandler):
    settings: Settings
    files: dict[str, File]

    def __init__(self, settings: Settings, ignore_patterns=None):
        super().__init__(patterns=settings.file_extensions, ignore_patterns=ignore_patterns, ignore_directories=True)

        self.settings = settings
        self.files = {}

    def add_if_not_exists(self, path: str) -> File:
        if path not in self.files:
            self.files[path] = File(name=path, last_line=0)
        return self.files[path]

    def on_modified(self, event):
        if event.event_type == EVENT_TYPE_CLOSED_NO_WRITE or event.event_type == EVENT_TYPE_CLOSED:
            return
        logging.warn(f"Modified: {event.src_path}")

        file = self.add_if_not_exists(event.src_path)
        last_line, dump = get_file_dump(file.name, file.last_line)
        self.files[event.src_path].last_line = last_line

        if len(dump) == 0:
            return

        # TODO отправлять дамп в main
        logging.warning(f"Dump:\n{dump}")

    def on_created(self, event):
        logging.warn(f"Created: {event.src_path}")

        self.files[event.src_path] = self.add_if_not_exists(event.src_path)

    def on_deleted(self, event):
        logging.warn(f"Deleted: {event.src_path}")

        if event.src_path in self.files:
            del self.files[event.src_path]

    def on_moved(self, event):
        pass
