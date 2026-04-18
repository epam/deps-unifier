from uuid import uuid4

from deps_unified_data import CellCoordinates, ElementId, ICellRepository, Table


def test_cells_of_ids(table: Table, cell_repository: ICellRepository):
    cell = table.add_cell(CellCoordinates(1, 1, 2, 2), uuid4().hex, 1.0)
    cell_repository.save_all([cell])

    assert [cell] == cell_repository.cells_of_ids(table.id.value)


def test_cells_of_ids_spans(table: Table, cell_repository: ICellRepository):
    cell1 = table.add_cell(CellCoordinates(5, 1, 2, 2), uuid4().hex, 1.0)
    cell2 = table.add_cell(CellCoordinates(1, 5, 2, 2), uuid4().hex, 1.0)

    cell_repository.save_all([cell1, cell2])

    assert [cell1] == cell_repository.cells_of_ids(table.id.value, column_span=(5, 100))
    assert [cell2] == cell_repository.cells_of_ids(table.id.value, row_span=(5, 100))


def test_cells_of_ids_not_found(cell_repository: ICellRepository):
    assert [] == cell_repository.cells_of_ids(uuid4().hex)
