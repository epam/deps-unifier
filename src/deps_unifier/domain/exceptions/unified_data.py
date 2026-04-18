from .base import ForbiddenError

__all__ = ["UnifiedDataForbiddenError"]


class UnifiedDataForbiddenError(ForbiddenError):
    code = "unified_data_forbidden_error"
