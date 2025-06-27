from typing import Annotated
from pydantic import Field
from pydantic.types import StringConstraints

StrippedStr = Annotated[str, StringConstraints(strip_whitespace=True)]

CaseInsensitiveStr = Annotated[StrippedStr, StringConstraints(to_lower=True)]

ShortenedStr = Annotated[StrippedStr, StringConstraints(max_length=255)]

ValidPathName = Annotated[ShortenedStr, Field(max_length=255, pattern=r"^[\w\s\d_\-]+$")]

ValidPath = Annotated[StrippedStr, Field(max_length=255, pattern=r"^[\w\s\d_\-\/]+$")]