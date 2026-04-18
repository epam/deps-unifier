from uuid import uuid4

from deps_unified_data import CellCoordinates, ElementId, ICellRepository, Table


def test_save_all(table: Table, cell_repository: ICellRepository):
    cell = table.add_cell(CellCoordinates(1, 1, 2, 2), uuid4().hex, 1.0)

    cell_repository.save_all([cell])

    assert [cell] == cell_repository.cells_of_ids(table.id.value)


def test_save_all_cell_without_word(table: Table, cell_repository: ICellRepository):
    cell = table.add_cell(CellCoordinates(1, 1, 2, 2))

    cell_repository.save_all([cell])

    assert [cell] == cell_repository.cells_of_ids(table.id.value)


def test_save_all_cell_without_confidence(table: Table, cell_repository: ICellRepository):
    cell = table.add_cell(CellCoordinates(1, 1, 2, 2), content=uuid4().hex)

    cell_repository.save_all([cell])

    cells = cell_repository.cells_of_ids(table.id.value)

    assert [cell] == cells

    test_cell = cells[0]

    assert not test_cell.value


def test_save_all_cell_without_content(table: Table, cell_repository: ICellRepository):
    cell = table.add_cell(CellCoordinates(1, 1, 2, 2), confidence=1.0)

    cell_repository.save_all([cell])

    cells = cell_repository.cells_of_ids(table.id.value)

    assert [cell] == cells

    test_cell = cells[0]

    assert not test_cell.value
