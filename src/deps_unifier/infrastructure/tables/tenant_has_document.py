from sqlalchemy import Column, Index, String, Table

from deps_unifier.extras.datasource import metadata

tenant_has_document_table = Table(
    "tenant_has_document",
    metadata,
    Column("tenant_id", String(150), nullable=False),
    Column("document_id", String(150), nullable=False, unique=True),
    Index("tenant_id_document_id_index", "tenant_id", "document_id", unique=True),
)
