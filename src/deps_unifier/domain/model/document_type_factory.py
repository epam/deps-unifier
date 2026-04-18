from deps_unifier.domain.model import (
    CommandChannel,
    DocumentType,
    DocumentTypeId,
    Tenant,
)


class DocumentTypeFactory:
    @staticmethod
    def create(id_: str, tenant_id: str):
        return DocumentType(id_=DocumentTypeId(id_), tenant=Tenant(tenant_id), command_channel=CommandChannel())
