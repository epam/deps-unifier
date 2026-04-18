from sqlalchemy import Column, Float, Integer, String, Table

from deps_unifier.extras.datasource import metadata

table_cells = Table(
    "table_cells",
    metadata,
    Column("table_id", String, primary_key=True, nullable=False),
    Column("row", Integer, primary_key=True, nullable=False),
    Column("column", Integer, primary_key=True, nullable=False),
    Column("value", String, nullable=True),
    Column("confidence", Float, nullable=True),
    Column("row_span", Integer, nullable=False),
    Column("column_span", Integer, nullable=False),
)
