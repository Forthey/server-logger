from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class DeclareExistenceRequest(_message.Message):
    __slots__ = ("secret_key", "alias")
    SECRET_KEY_FIELD_NUMBER: _ClassVar[int]
    ALIAS_FIELD_NUMBER: _ClassVar[int]
    secret_key: str
    alias: str
    def __init__(self, secret_key: _Optional[str] = ..., alias: _Optional[str] = ...) -> None: ...

class DeclareExistenceResponse(_message.Message):
    __slots__ = ("access_granted", "token")
    ACCESS_GRANTED_FIELD_NUMBER: _ClassVar[int]
    TOKEN_FIELD_NUMBER: _ClassVar[int]
    access_granted: bool
    token: str
    def __init__(self, access_granted: bool = ..., token: _Optional[str] = ...) -> None: ...

class DirectoryStatus(_message.Message):
    __slots__ = ("id", "is_missing")
    ID_FIELD_NUMBER: _ClassVar[int]
    IS_MISSING_FIELD_NUMBER: _ClassVar[int]
    id: int
    is_missing: bool
    def __init__(self, id: _Optional[int] = ..., is_missing: bool = ...) -> None: ...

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
