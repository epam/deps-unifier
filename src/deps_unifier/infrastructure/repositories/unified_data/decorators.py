from functools import wraps

from deps_object_storage import FileNotFound

from deps_unifier.domain.exceptions import UnifiedDataNotFound


def exceptions_handler(fn):
    @wraps(fn)
    def wrap(self, document_id, *args, **kwargs):  # noqa: WPS430
        try:
            res = fn(self, document_id, *args, **kwargs)
        except FileNotFound:
            raise UnifiedDataNotFound(f"Unified data with {document_id} document id not found")
        return res

    return wrap
