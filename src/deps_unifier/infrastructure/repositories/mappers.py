from typing import Any

from deps_unifier.domain.model import (
    CommandChannel,
    DocumentType,
    DocumentTypeId,
    Tenant,
)


class DocumentTypeMapper:
    @staticmethod
    def to_dict(document_type: DocumentType) -> dict[str, Any]:
        return {
            "id": str(document_type.id.id),
            "tenant": document_type.tenant.id,
            "command_channel": document_type.command_channel.name,
        }

    @staticmethod
    def from_dict(document_type: dict[str, Any]) -> DocumentType:
        return DocumentType(
            id_=DocumentTypeId(document_type["id"]),
            tenant=Tenant(document_type["tenant"]),
            command_channel=CommandChannel(document_type["command_channel"]),
        )
