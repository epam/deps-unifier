from random import randint, uniform
from uuid import uuid4

import pytest
from deps_unified_data import (
    Bbox,
    CellCoordinates,
    ICellRepository,
    IUnifiedDataRepository,
    UnifiedDataFactory,
)

from deps_unifier.application import CellService
from deps_unifier.domain.exceptions import UnifierException


def test_find_cells(
    document_id: str,
    cell_service: CellService,
    fake_cell_repository: ICellRepository,
    fake_unified_data_repository: IUnifiedDataRepository,
):
    unified_data = UnifiedDataFactory.make_unified_data(document_id)
    table = (
        unified_data.table_builder.for_page(randint(0, 100))
        .with_name(uuid4().hex)
        .with_coordinates(
            Bbox(
                uniform(0.0, 0.7),
                uniform(0.0, 0.7),
                uniform(0.0, 0.25),
                uniform(0.0, 0.25),
            )
        )
        .build()
    )
    cell = table.add_cell(CellCoordinates(1, 1, 2, 2), uuid4().hex, 1.0)

    fake_unified_data_repository.save(unified_data)
    fake_cell_repository.save_all([cell])

    cells = cell_service.find_cells(document_id, table.id.value, (0, 100), (0, 100))

    assert [cell] == cells


def test_not_find_cells(
    document_id: str,
    cell_service: CellService,
    fake_cell_repository: ICellRepository,
    fake_unified_data_repository: IUnifiedDataRepository,
):
    unified_data = UnifiedDataFactory.make_unified_data(document_id)
    table = (
        unified_data.table_builder.for_page(randint(0, 100))
        .with_name(uuid4().hex)
        .with_coordinates(
            Bbox(
                uniform(0.0, 0.7),
                uniform(0.0, 0.7),
                uniform(0.0, 0.25),
                uniform(0.0, 0.25),
            )
        )
        .build()
    )
    cell = table.add_cell(CellCoordinates(1000, 1, 2, 2), uuid4().hex, 1.0)

    fake_unified_data_repository.save(unified_data)
    fake_cell_repository.save_all([cell])

    cells = cell_service.find_cells(document_id, table.id.value, (0, 100), (0, 100))

    assert [] == cells


def test_unified_has_not_table(
    document_id: str,
    cell_service: CellService,
    fake_unified_data_repository: IUnifiedDataRepository,
):
    unified_data = UnifiedDataFactory.make_unified_data(document_id)

    fake_unified_data_repository.save(unified_data)
    with pytest.raises(UnifierException):
        cell_service.find_cells(document_id, uuid4().hex, (0, 100), (0, 100))
