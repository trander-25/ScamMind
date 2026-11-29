"""Validation defaults shared only within this package."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

Identifier = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, strict=True)]
Text = Annotated[str, StringConstraints(min_length=1, strict=True)]


class Contract(BaseModel):
    """Reject unknown fields and mutation of validated attributes."""

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
