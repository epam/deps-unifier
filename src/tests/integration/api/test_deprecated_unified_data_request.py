from http import HTTPStatus
from random import randint, uniform
from uuid import uuid4

from deps_unified_data import Bbox, CellCoordinates, UnifiedData
from deps_unified_data.serializers import SerializedUnifiedData

from deps_unifier import constants
from deps_unifier.infrastructure.repositories.unified_data.queries import (
    UnifiedDataFilterObject,
)

unified_data_endpoint = f"{constants.API_PREFIX}/unified_data"


def test_get_unified_data_by_document_id__deprecated(
    client, unified_data: UnifiedData, unified_data_service, cell_service
):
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

    unified_data_service.save_unified_data(unified_data)
    cell_service.save([cell])

    response = client.get(f"{unified_data_endpoint}/deprecated/{unified_data.document_id}")

    assert response.status_code == HTTPStatus.OK
    assert SerializedUnifiedData(**response.json()) == SerializedUnifiedData.from_model(unified_data)
