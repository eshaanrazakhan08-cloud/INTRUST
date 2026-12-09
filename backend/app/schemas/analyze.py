
from typing import Literal

from pydantic import BaseModel, Field


class AnalyzeTextRequest(BaseModel):
    input_type: Literal["text", "url"]
    content: str = Field(min_length=1, max_length=100000)
    source_platform: str | None = None
