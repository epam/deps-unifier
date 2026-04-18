from dataclasses import dataclass

from deps_message_flow.events.common import DomainEvent

__all__ = [
    "UnifierPluginAttached",
    "DocumentTypeCreated",
    "DocumentDeleted",
    "DeleteFiles",
    "DocumentTypeDeleted",
    "ReferenceLayoutDeleted",
]


@dataclass
class UnifierPluginAttached(DomainEvent):
    document_type: str
    command_channel: str


@dataclass
class DocumentTypeCreated(DomainEvent):
    document_type: str
    tenant: str


@dataclass
class DocumentDeleted(DomainEvent):
    document_id: int


@dataclass
class DocumentTypeDeleted(DomainEvent):
    document_type: str
    tenant: str


@dataclass
class DeleteFiles(DomainEvent):
    file_paths: list[str]


@dataclass
class ReferenceLayoutDeleted(DomainEvent):
    reference_layout_id: str
