from abc import ABC, abstractmethod
from typing import Any, Optional

__all__ = ["IUnificationService"]


class IUnificationService(ABC):
    @abstractmethod
    def unify(
        self,
        document_id: str,
        files: list[str],
        document_type_id: Optional[str],
        extra_headers: Optional[dict[str, Any]] = None,
    ) -> None:
        pass
