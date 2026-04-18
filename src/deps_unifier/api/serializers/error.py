from pydantic import BaseModel

__all__ = [
    "SerializedError",
]


class SerializedError(BaseModel):
    code: str
    message: str
