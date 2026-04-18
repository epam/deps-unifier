from abc import ABC, abstractmethod
from typing import Optional

from deps_unifier.domain.model import DocumentType

__all__ = ["IDocumentTypeRepository"]


class IDocumentTypeRepository(ABC):
    @abstractmethod
    def get(self, document_type_id: str) -> Optional[DocumentType]:
        pass

    @abstractmethod
    def find_by_id_for_tenant(self, document_type_id: str, tenant_id: str) -> DocumentType:
        pass

    @abstractmethod
    def save(self, document_type: DocumentType) -> None:
        pass

    @abstractmethod
    def update(self, document_type: DocumentType) -> None:
        pass

    @abstractmethod
    def save_all(self, document_types: list[DocumentType]) -> None:
        pass

    @abstractmethod
    def delete(self, document_type: DocumentType) -> None:
        pass
