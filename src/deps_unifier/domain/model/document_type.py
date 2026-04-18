from deps_unifier.domain.guards.checks import ImmutableCheck
from deps_unifier.domain.guards.guard import Guard
from deps_unifier.domain.model.command_channel import CommandChannel
from deps_unifier.domain.model.document_type_id import DocumentTypeId
from deps_unifier.domain.model.tenant import Tenant

__all__ = [
    "DocumentType",
]


class DocumentType:
    id = Guard[DocumentTypeId](DocumentTypeId, ImmutableCheck())
    tenant = Guard[Tenant](Tenant, ImmutableCheck())
    command_channel = Guard[CommandChannel](CommandChannel)

    def __init__(self, id_: DocumentTypeId, tenant: Tenant, command_channel: CommandChannel) -> None:
        self.id = id_
        self.tenant = tenant
        self.command_channel = command_channel

    def __eq__(self, other: object) -> bool:
        return isinstance(other, DocumentType) and other.id == self.id

    def attach_command_channel(self, name: str):
        self.command_channel = CommandChannel(name)
        return self
