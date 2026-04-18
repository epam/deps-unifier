from typing import Any, Optional

from deps_unified_data import Cell, ICellRepository, Span
from sqlalchemy import and_, delete, select
from sqlalchemy.dialects.postgresql import Insert, insert

from deps_unifier.extras.datasource import Database
from deps_unifier.infrastructure.tables import table_cells

from .mappers import CellMapper

__all__ = ["CellRepository"]


class CellRepository(ICellRepository):
    def __init__(self, database: Database):
        self.db = database

    def cells_of_ids(
        self,
        table_id: str,
        *,
        column_span: Optional[Span] = None,
        row_span: Optional[Span] = None,
    ) -> list[Cell]:
        query = (
            select(
                [
                    table_cells.c.table_id,
                    table_cells.c.row,
                    table_cells.c.column,
                    table_cells.c.value,
                    table_cells.c.confidence,
                    table_cells.c.row_span,
                    table_cells.c.column_span,
                ],
            )
            .where(and_(*self.make_cell_span_filter(table_id, column_span, row_span)))
            .order_by(
                table_cells.c.row,
                table_cells.c.column,
            )
        )

        with self.db.connection() as conn:
            return [CellMapper.from_dict(raw_cell) for raw_cell in conn.execute(query).fetchall()]

    def save_all(self, cells: list[Cell]) -> None:
        with self.db.connection() as conn:
            conn.execute(self._insert_statement, [CellMapper.to_dict(cell) for cell in cells])

    def save_all_raw(self, cells_raw: list[dict[str, Any]]) -> None:
        with self.db.connection() as conn:
            conn.execute(self._insert_statement, cells_raw)

    def delete_all(self, table_ids: list[str]) -> None:
        with self.db.connection() as conn:
            conn.execute(delete(table_cells).where(table_cells.c.table_id.in_(table_ids)))

    @staticmethod
    def make_cell_span_filter(
        table_id: str,
        column_span: Optional[Span] = None,
        row_span: Optional[Span] = None,
    ) -> list[Any]:
        filter_ = [table_cells.c.table_id == table_id]

        if column_span is not None:
            first_column, last_column = column_span
            filter_.append(table_cells.c.column.between(first_column, last_column))

        if row_span is not None:
            first_row, last_row = row_span
            filter_.append(table_cells.c.row.between(first_row, last_row))

        return filter_

    @property
    def _insert_statement(self) -> Insert:
        command = insert(table_cells)

        return command.on_conflict_do_update(
            index_elements=[
                table_cells.c.table_id,
                table_cells.c.row,
                table_cells.c.column,
            ],
            set_={
                "value": command.excluded.value,
                "confidence": command.excluded.confidence,
                "row_span": command.excluded.row_span,
                "column_span": command.excluded.column_span,
            },
        )
