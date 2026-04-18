from typing import Any, Optional

from deps_unifier.domain.exceptions import DocumentTypeExists, NotFoundError
from deps_unifier.domain.interfaces.repositories.document_type import (
    IDocumentTypeRepository,
)
from deps_unifier.domain.model import DocumentType


class FakeDocumentTypeRepository(IDocumentTypeRepository):
    def __init__(self) -> None:
        self._db: dict[str, Any] = {}

    def get(self, document_type_id: str) -> Optional[DocumentType]:
        return self._db.get(document_type_id)

    def find_by_id_for_tenant(self, document_type_id: str, tenant_id: str) -> DocumentType:
        document_type = self._db.get(document_type_id)
        if document_type is None or document_type.tenant.id != tenant_id:
            raise NotFoundError

        return document_type

    def save(self, document_type: DocumentType) -> None:
        if (doc_type := self._db.get(document_type.id.id)) is None:
            self._db.update({document_type.id.id: document_type})
        else:
            raise DocumentTypeExists

    def update(self, document_type: DocumentType) -> None:
        if (doc_type := self._db.get(document_type.id.id)) is not None:
            self._db[doc_type.id.id] = document_type

    def save_all(self, document_types: list[DocumentType]) -> None:
        for document_type in document_types:
            self._db[document_type.id.id] = document_type

    def delete(self, document_type: DocumentType) -> None:
        document_type = self._db.get(document_type.id.id)
        if document_type is not None and document_type.tenant.id == document_type.tenant.id:
            self._db.pop(document_type.id.id)
