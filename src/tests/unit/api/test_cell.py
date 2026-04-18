import json
from http import HTTPStatus
from random import randint, uniform
from uuid import uuid4

from deps_unified_data import Bbox, CellCoordinates, ICellRepository, UnifiedData
from deps_unified_data.serializers import SerializedCell

from deps_unifier import constants

cell_endpoint = f"{constants.API_PREFIX}/cells"


def test_save_cell(client, unified_data: UnifiedData, fake_cell_repository: ICellRepository):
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
    expected_cells = [SerializedCell.from_model(cell).model_dump(by_alias=True)]

    response = client.post(f"{cell_endpoint}", data=json.dumps(expected_cells))

    assert response.status_code == HTTPStatus.CREATED
    assert [cell] == fake_cell_repository.cells_of_ids(table.id.value, column_span=(0, 100), row_span=(0, 100))
