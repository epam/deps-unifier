from typing import Any, Optional

from deps_unified_data import (
    Cell,
    CellCoordinates,
    ElementId,
    ICellRepository,
    Span,
    Word,
)

__all__ = ["FakeCellRepository"]


class FakeCellRepository(ICellRepository):
    def __init__(self) -> None:
        self._db: dict[Any, Any] = {}

    def cells_of_ids(
        self,
        table_id: str,
        *,
        column_span: Optional[Span] = None,
        row_span: Optional[Span] = None,
    ) -> list[Cell]:
        cells = []

        for id, cell in self._db.items():
            cell_table_id, column, row = id
            if (
                table_id == cell_table_id
                and column_span[0] <= column <= column_span[1]
                and row_span[0] < row < row_span[1]
            ):
                cells.append(cell)

        return cells

    def save_all(self, cells: list[Cell]) -> None:
        self._db.update({cell.id: cell for cell in cells})

    def save_all_raw(self, cells_raw: list[dict[str, Any]]) -> None:
        for cell_raw in cells_raw:
            cell = Cell.with_value(
                value=Word(content=cell_raw["value"], confidence=cell_raw["confidence"]),
                table_id=ElementId(cell_raw["table_id"]),
                coordinates=CellCoordinates(
                    column=cell_raw["column"],
                    row=cell_raw["row"],
                    column_span=cell_raw["column_span"],
                    row_span=cell_raw["row_span"],
                ),
            )
            self._db[cell.id] = cell

    def delete_all(self, table_ids: list[str]) -> None:
        for id in filter(lambda id: id[0] in table_ids, self._db):
            del self._db[id]
