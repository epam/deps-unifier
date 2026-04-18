from pydantic import BaseModel, Field

__all__ = [
    "SerializedBuildInfo",
]


class SerializedBuildInfo(BaseModel):
    build_tag: str = Field(default="", alias="buildTag")
    build_date: str = Field(default="", alias="buildDate")
    commit_hash: str = Field(default="", alias="commitHash")

    class Config:
        validate_by_name = True
