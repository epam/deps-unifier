from uuid import uuid4

from deps_unified_data import CellCoordinates, ElementId, ICellRepository, Table


def test_delete_all(table: Table, cell_repository: ICellRepository):
    cell = table.add_cell(CellCoordinates(1, 1, 2, 2), uuid4().hex, 1.0)
    cell_repository.save_all([cell])

    cell_repository.delete_all([table.id.value])

    assert [] == cell_repository.cells_of_ids(table.id.value)
