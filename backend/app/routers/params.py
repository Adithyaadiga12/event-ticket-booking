"""Shared path parameter types."""
from typing import Annotated

from fastapi import Path

# SQLite ids are signed 64-bit integers; anything larger cannot be queried.
RecordId = Annotated[int, Path(ge=1, le=2**63 - 1)]
