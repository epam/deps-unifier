from sqlalchemy import Column, String, Table, UniqueConstraint

from deps_unifier.extras.datasource import metadata

document_type_table = Table(
    "document_type",
    metadata,
    Column("id", String(150), primary_key=True),
    Column("tenant", String(150), nullable=False),
    Column("command_channel", String(150)),
    UniqueConstraint("id", "tenant", name="document_type_tenant_unique_constraint"),
)
