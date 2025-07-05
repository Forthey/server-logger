from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class DeclareExistenceRequest(_message.Message):
    __slots__ = ("secret_key", "fake_ip")
    SECRET_KEY_FIELD_NUMBER: _ClassVar[int]
    FAKE_IP_FIELD_NUMBER: _ClassVar[int]
    secret_key: str
    fake_ip: str
    def __init__(self, secret_key: _Optional[str] = ..., fake_ip: _Optional[str] = ...) -> None: ...

class DeclareExistenceResponse(_message.Message):
    __slots__ = ("access_granted",)
    ACCESS_GRANTED_FIELD_NUMBER: _ClassVar[int]
    access_granted: bool
    def __init__(self, access_granted: bool = ...) -> None: ...

class DirectoriesSubscribeRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class Directory(_message.Message):
    __slots__ = ("directory_id", "path")
    DIRECTORY_ID_FIELD_NUMBER: _ClassVar[int]
    PATH_FIELD_NUMBER: _ClassVar[int]
    directory_id: int
    path: str
    def __init__(self, directory_id: _Optional[int] = ..., path: _Optional[str] = ...) -> None: ...

class SettingsSubscribeRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class SettingsList(_message.Message):
    __slots__ = ("settings",)
    SETTINGS_FIELD_NUMBER: _ClassVar[int]
    settings: _containers.RepeatedCompositeFieldContainer[Settings]
    def __init__(self, settings: _Optional[_Iterable[_Union[Settings, _Mapping]]] = ...) -> None: ...

class Settings(_message.Message):
    __slots__ = ("id", "directory_id", "directory_path", "keywords", "file_extensions")
    ID_FIELD_NUMBER: _ClassVar[int]
    DIRECTORY_ID_FIELD_NUMBER: _ClassVar[int]
    DIRECTORY_PATH_FIELD_NUMBER: _ClassVar[int]
    KEYWORDS_FIELD_NUMBER: _ClassVar[int]
    FILE_EXTENSIONS_FIELD_NUMBER: _ClassVar[int]
    id: int
    directory_id: int
    directory_path: str
    keywords: _containers.RepeatedScalarFieldContainer[str]
    file_extensions: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, id: _Optional[int] = ..., directory_id: _Optional[int] = ..., directory_path: _Optional[str] = ..., keywords: _Optional[_Iterable[str]] = ..., file_extensions: _Optional[_Iterable[str]] = ...) -> None: ...

class NotifyDirectoryMissingRequest(_message.Message):
    __slots__ = ("directory",)
    DIRECTORY_FIELD_NUMBER: _ClassVar[int]
    directory: Directory
    def __init__(self, directory: _Optional[_Union[Directory, _Mapping]] = ...) -> None: ...

class EmptyMessage(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class FileDump(_message.Message):
    __slots__ = ("directory_id", "filename", "begin_line_number", "dump")
    DIRECTORY_ID_FIELD_NUMBER: _ClassVar[int]
    FILENAME_FIELD_NUMBER: _ClassVar[int]
    BEGIN_LINE_NUMBER_FIELD_NUMBER: _ClassVar[int]
    DUMP_FIELD_NUMBER: _ClassVar[int]
    directory_id: int
    filename: str
    begin_line_number: int
    dump: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, directory_id: _Optional[int] = ..., filename: _Optional[str] = ..., begin_line_number: _Optional[int] = ..., dump: _Optional[_Iterable[str]] = ...) -> None: ...
