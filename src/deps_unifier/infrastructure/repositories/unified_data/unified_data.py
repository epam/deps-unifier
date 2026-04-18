from deps_object_storage import ObjectStorage
from deps_unified_data import IUnifiedDataRepository, UnifiedData
from sqlalchemy import and_, delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import StatementError

from deps_unifier.api.auth import get_current_user_organisation
from deps_unifier.domain.exceptions import (
    UnifiedDataForbiddenError,
    UnifiedDataNotFound,
)
from deps_unifier.extras.datasource import Database
from deps_unifier.infrastructure.repositories.constants import DatabaseErrorTypeEnum
from deps_unifier.infrastructure.repositories.error_extractor import (
    extract_database_error_type,
)
from deps_unifier.infrastructure.repositories.unified_data import (
    UnifiedDataMapper,
    exceptions_handler,
)
from deps_unifier.infrastructure.repositories.unified_data.queries import (
    UnifiedDataFilterer,
    UnifiedDataFilterObject,
)
from deps_unifier.infrastructure.tables import tenant_has_document_table


class UnifiedDataRepository(IUnifiedDataRepository):
    FILEPATH = "unified_data/"

    def __init__(self, storage_client: ObjectStorage, database: Database):
        self._storage_client = storage_client
        self._db = database

    def save(self, unified_data: UnifiedData) -> UnifiedData:
        self._grant_access(unified_data.document_id)
        file_path = self._get_file_path(unified_data.document_id)
        udata_json = UnifiedDataMapper.to_json(unified_data)
        self._storage_client.upload(
            path=file_path,
            content=udata_json,
            replace_if_exists=True,
        )

        return unified_data

    @exceptions_handler
    def find(self, document_id: str) -> UnifiedData:
        self._check_access(document_id)
        file_path = self._get_file_path(document_id)
        udata_json = self._storage_client.download(path=file_path)

        return UnifiedDataMapper.from_json(udata_json)

    @exceptions_handler
    def delete(self, document_id: str) -> None:
        self._check_access(document_id)
        file_path = self._get_file_path(document_id)
        self._storage_client.delete(path=file_path)
        self._delete_access(document_id)

    @exceptions_handler
    def find_by_filter(self, document_id: str, filtering: UnifiedDataFilterObject) -> UnifiedData:
        self._check_access(document_id)
        file_path = self._get_file_path(document_id)
        udata_json = self._storage_client.download(path=file_path)
        udata_dict = UnifiedDataFilterer(udata_json).filter(filtering)

        return UnifiedDataMapper.from_dict(udata_dict)

    def _get_file_path(self, document_id: str) -> str:
        return f"{self.FILEPATH}{document_id}.json"

    def _grant_access(self, document_id: str) -> None:
        try:
            self._check_access(document_id)
        except UnifiedDataNotFound:
            self._add_document_for_tenant(document_id)

    def _check_access(self, document_id: str) -> None:
        tenant = get_current_user_organisation()
        with self._db.connection() as conn:
            res = conn.execute(
                select([tenant_has_document_table]).where(
                    and_(
                        tenant_has_document_table.c.tenant_id == tenant,
                        tenant_has_document_table.c.document_id == document_id,
                    ),
                ),
            ).fetchone()
        if not res:
            raise UnifiedDataNotFound(f"Unified data with {document_id} document id not found")

    def _delete_access(self, document_id: str) -> None:
        tenant = get_current_user_organisation()
        with self._db.connection() as conn:
            conn.execute(
                delete(tenant_has_document_table).where(
                    and_(
                        tenant_has_document_table.c.document_id == document_id,
                        tenant_has_document_table.c.tenant_id == tenant,
                    ),
                ),
            )

    def _add_document_for_tenant(self, document_id: str) -> None:
        tenant = get_current_user_organisation()
        with self._db.connection() as conn:
            try:
                conn.execute(insert(tenant_has_document_table).values(tenant_id=tenant, document_id=document_id))
            except StatementError as err:
                if extract_database_error_type(err, self._db) == DatabaseErrorTypeEnum.UNIQUE_VIOLATION:
                    raise UnifiedDataForbiddenError(f"Document with id {document_id} belongs to another tenant")
                raise
