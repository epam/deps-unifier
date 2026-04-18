from dataclasses import dataclass
from typing import Any, Optional

from deps_message_flow.commands.common import Command

__all__ = [
    "GetDocumentTypes",
    "GetDocumentTypesReply",
    "UnifyDocument",
    "PerformUnification",
    "PerformUnificationReply",
    "DeleteCells",
    "UnifyContainerDocument",
]


class GetDocumentTypes(Command):
    pass  # noqa: WPS604


@dataclass
class GetDocumentTypesReply(Command):
    document_types: list[dict[str, Any]]


@dataclass
class UnifyDocument(Command):
    document_id: str
    files: list[str]


@dataclass
class UnifyContainerDocument(Command):
    document_id: int
    file_path: str


@dataclass
class PerformUnification(Command):
    document_id: str
    document_type_id: Optional[str]
    files: list[str]


@dataclass
class PerformUnificationReply(Command):
    error_type: Optional[str]
    error_message: Optional[str]


@dataclass
class DeleteCells(Command):
    table_ids: list[str]
