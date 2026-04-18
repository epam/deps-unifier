from typing import Optional

from sqlalchemy import Column, and_, delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import StatementError

from deps_unifier.domain.exceptions import (
    DocumentTypeExists,
    NotFoundError,
    UnifierException,
)
from deps_unifier.domain.interfaces import IDocumentTypeRepository  # type: ignore
from deps_unifier.domain.model import DocumentType, DocumentTypeId
from deps_unifier.extras.datasource import Database
from deps_unifier.infrastructure.repositories.constants import DatabaseErrorTypeEnum
from deps_unifier.infrastructure.repositories.error_extractor import (
    extract_database_error_type,
)
from deps_unifier.infrastructure.repositories.mappers import DocumentTypeMapper
from deps_unifier.infrastructure.tables import document_type_table


class DocumentTypeRepository(IDocumentTypeRepository):
    def __init__(self, database: Database):
        self.db = database

    @property
    def document_type_columns(self) -> list[Column]:
        return [
            document_type_table.c.id,
            document_type_table.c.tenant,
            document_type_table.c.command_channel,
        ]

    def get(self, document_type_id: str) -> Optional[DocumentType]:
        doc_type_id = DocumentTypeId(document_type_id)

        query = select(self.document_type_columns).where(document_type_table.c.id == doc_type_id.id)

        with self.db.connection() as conn:
            rows = conn.execute(query).fetchone()
            if not rows:
                return None
            return DocumentTypeMapper.from_dict(rows)

    def find_by_id_for_tenant(self, document_type_id: str, tenant_id: str) -> DocumentType:
        query = select(self.document_type_columns).where(
            and_(
                document_type_table.c.tenant == tenant_id,
                document_type_table.c.id == document_type_id,
            ),
        )

        with self.db.connection() as conn:
            rows = conn.execute(query).fetchone()
            if not rows:
                raise NotFoundError(f"Document type with id {document_type_id} not found.")

            return DocumentTypeMapper.from_dict(rows)

    def save(self, document_type: DocumentType) -> None:
        raw_document_type = DocumentTypeMapper.to_dict(document_type)
        try:
            with self.db.connection() as conn:
                insert_query = insert(document_type_table).values(**raw_document_type)
                conn.execute(insert_query)
        except StatementError as err:
            if extract_database_error_type(err, self.db) == DatabaseErrorTypeEnum.UNIQUE_VIOLATION:
                raise DocumentTypeExists(f"Document_type with id: {document_type.id.id} already exists.")
            raise UnifierException(str(err))

    def update(self, document_type: DocumentType) -> None:
        raw_document_type = DocumentTypeMapper.to_dict(document_type)
        with self.db.connection() as conn:
            update_query = (
                update(document_type_table)
                .where(document_type_table.c.id == raw_document_type["id"])
                .values(**raw_document_type)
            )
            conn.execute(update_query)

    def save_all(self, document_types: list[DocumentType]) -> None:
        if not document_types:
            return
        raw_document_types = [DocumentTypeMapper.to_dict(doc_type) for doc_type in document_types]
        with self.db.connection() as conn:
            insert_query = insert(document_type_table).values(raw_document_types)
            save_query = insert_query.on_conflict_do_update(
                constraint=document_type_table.primary_key,
                set_=dict(insert_query.excluded),
            )
            conn.execute(save_query)

    def delete(self, document_type: DocumentType) -> None:
        query = delete(document_type_table).where(
            and_(
                document_type_table.c.tenant == document_type.tenant.id,
                document_type_table.c.id == document_type.id.id,
            ),
        )
        with self.db.connection() as conn:
            conn.execute(query)
