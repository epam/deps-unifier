from typing import Any, Optional

from deps_unified_data import Cell, ICellRepository, IUnifiedDataRepository, Span

from deps_unifier.domain.exceptions import UnifierException

__all__ = ["CellService"]


class CellService:
    def __init__(self, cell_repository: ICellRepository, unified_data_repository: IUnifiedDataRepository) -> None:
        self._unified_data_repository = unified_data_repository
        self._cell_repository = cell_repository

    def find_cells(
        self,
        document_id: str,
        table_id: str,
        column_span: Optional[Span] = None,
        row_span: Optional[Span] = None,
    ) -> list[Cell]:
        unified_data = self._unified_data_repository.find(document_id)

        if unified_data.has_table(table_id):
            return self._cell_repository.cells_of_ids(table_id, column_span=column_span, row_span=row_span)

        raise UnifierException(f"Unified data for document {document_id} hasn't table with id {table_id}")

    def save(self, cells: list[Cell]) -> None:
        self._cell_repository.save_all(cells)

    def save_raw(self, cells_raw: list[dict[str, Any]]) -> None:
        self._cell_repository.save_all_raw(cells_raw)

    def delete(self, table_ids: list[str]) -> None:
        self._cell_repository.delete_all(table_ids)
