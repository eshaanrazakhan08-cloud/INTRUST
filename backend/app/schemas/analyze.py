
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class AnalyzeTextRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    input_type: Literal["text", "url"]
    content: str = Field(min_length=1, max_length=100000)
    source_platform: str | None = Field(
        default=None,
        max_length=100
    )
