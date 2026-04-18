from typing import Any, Dict

from deps_unified_data import IUnifiedDataRepository, UnifiedData

from deps_unifier.domain.exceptions import UnifiedDataNotFound
from deps_unifier.infrastructure.repositories.unified_data import UnifiedDataMapper
from deps_unifier.infrastructure.repositories.unified_data.queries import (
    UnifiedDataFilterer,
    UnifiedDataFilterObject,
)


class FakeUnifiedDataRepository(IUnifiedDataRepository):
    def __init__(self):
        self._storage: Dict[str, Any] = {}

    def save(self, unified_data: UnifiedData) -> UnifiedData:
        self._storage[unified_data.document_id] = unified_data

        return unified_data

    def find(self, document_id: str) -> UnifiedData:
        if document_id in self._storage:
            return self._storage[document_id]
        else:
            raise UnifiedDataNotFound(f"Unified data with {document_id} document id not found")

    def delete(self, document_id: str) -> None:
        if document_id in self._storage:
            del self._storage[document_id]
        else:
            raise UnifiedDataNotFound(f"Unified data with {document_id} document id not found")

    def find_by_filter(self, document_id: str, filtering: UnifiedDataFilterObject) -> UnifiedData:
        if document_id in self._storage:
            unified_data = self._storage[document_id]
        else:
            raise UnifiedDataNotFound(f"Unified data with {document_id} document id not found")

        udata_json = UnifiedDataMapper.to_json(unified_data)
        udata_dict = UnifiedDataFilterer(udata_json).filter(filtering)

        return UnifiedDataMapper.from_dict(udata_dict)
