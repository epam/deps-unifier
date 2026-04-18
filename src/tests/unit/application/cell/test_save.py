from uuid import uuid4

from deps_unified_data import Cell, CellCoordinates, ElementId, ICellRepository, Table

from deps_unifier.application import CellService


def test_save(cell_service: CellService, fake_cell_repository: ICellRepository):
    table = Table(ElementId(), 0)
    cell = table.add_cell(CellCoordinates(1, 1, 2, 2), uuid4().hex, 1.0)

    cell_service.save([cell])

    assert [cell] == fake_cell_repository.cells_of_ids(table.id.value, column_span=(0, 100), row_span=(0, 100))
