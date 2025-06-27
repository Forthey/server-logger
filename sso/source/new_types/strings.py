from typing import Annotated

from pydantic import Field
from pydantic.types import StringConstraints

StrippedStr = Annotated[str, StringConstraints(strip_whitespace=True)]
CaseInsensitiveStr = Annotated[StrippedStr, StringConstraints(to_lower=True)]

ValidPassword = Annotated[StrippedStr, Field(min_length=8, max_length=255, pattern=r"^[a-zA-Z0-9\-_.]+$")]
