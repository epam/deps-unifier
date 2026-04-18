import json
from http import HTTPStatus
from random import randint, uniform
from uuid import uuid4

from deps_unified_data import Bbox, CellCoordinates
from deps_unified_data.model import ElementType
from deps_unified_data.serializers import SerializedCell, SerializedUnifiedData

from deps_unifier import constants
from deps_unifier.api.serializers import SerializedPreprocessedImageList
from deps_unifier.infrastructure.repositories.unified_data.queries import (
    UnifiedDataFilterObject,
)

unified_data_endpoint = f"{constants.API_PREFIX}/unified_data"


def test_save_unified_data(client, unified_data):
    expected_unified_data_model = SerializedUnifiedData.from_model(unified_data)

    response = client.put(
        f"{unified_data_endpoint}/upsert-data", data=json.dumps(expected_unified_data_model.model_dump(by_alias=True))
    )

    assert response.status_code == HTTPStatus.OK

    received_unified_data_model = SerializedUnifiedData(**response.json())

    assert received_unified_data_model == expected_unified_data_model


def test_find_unified_data_by_document_id__success(client, unified_data, unified_data_service):
    unified_data_service.save_unified_data(unified_data)

    response = client.get(f"{unified_data_endpoint}/{unified_data.document_id}")

    assert response.status_code == HTTPStatus.OK
    assert SerializedUnifiedData(**response.json()) == SerializedUnifiedData.from_model(unified_data)


def test_find_unified_data_by_document_id__not_found(client, unified_data):
    response = client.get(f"{unified_data_endpoint}/{unified_data.document_id}")

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_find_unified_data_by_document_id__blob_name_filtering(client, unified_data, unified_data_service):
    unified_data_service.save_unified_data(unified_data)

    pos_text_blob_name = "abcd"

    expected_unified_data = unified_data_service.find_unified_data_by_filter(
        unified_data.document_id,
        UnifiedDataFilterObject(pos_text_blob_name=pos_text_blob_name),
    )

    response = client.get(f"{unified_data_endpoint}/{unified_data.document_id}?pos_text_blob_name={pos_text_blob_name}")

    assert response.status_code == HTTPStatus.OK
    assert SerializedUnifiedData(**response.json()) == SerializedUnifiedData.from_model(expected_unified_data)


def test_find_unified_data_by_document_id__types_filtering(client, unified_data, unified_data_service):
    unified_data_service.save_unified_data(unified_data)
    expected_unified_data = unified_data_service.find_unified_data_by_filter(
        unified_data.document_id,
        UnifiedDataFilterObject(unified_data_types={ElementType.POSITIONAL_TEXT, ElementType.IMAGE}),
    )

    response = client.get(
        f"{unified_data_endpoint}/{unified_data.document_id}"
        f"?unified_data_types={ElementType.POSITIONAL_TEXT.value}&unified_data_types={ElementType.IMAGE.value}",
    )

    assert response.status_code == HTTPStatus.OK
    assert SerializedUnifiedData(**response.json()) == SerializedUnifiedData.from_model(expected_unified_data)


def test_apply_transformation__success(
    client, unified_data, image_factory, preprocessed_images_factory, unified_data_service
):
    preprocessed_image = image_factory(original_image_id=unified_data.images[1].id)
    transformations = preprocessed_images_factory(images=[preprocessed_image])
    unified_data_service.save_unified_data(unified_data)

    response = client.patch(
        f"{unified_data_endpoint}/{unified_data.document_id}/transformations",
        data=json.dumps(SerializedPreprocessedImageList.from_model(transformations).model_dump(by_alias=True)),
    )

    assert response.status_code == HTTPStatus.NO_CONTENT
    assert preprocessed_image.original_image_id in [image.original_image_id for image in unified_data.images]


def test_apply_transformation__unified_data_not_found(client, document_id, preprocessed_images_factory):
    transformations = preprocessed_images_factory()

    response = client.patch(
        f"{unified_data_endpoint}/{document_id}/transformations",
        data=json.dumps(SerializedPreprocessedImageList.from_model(transformations).model_dump(by_alias=True)),
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_apply_transformation__unified_image_not_found(
    client, unified_data, preprocessed_images_factory, unified_data_service
):
    transformations = preprocessed_images_factory()
    unified_data_service.save_unified_data(unified_data)

    response = client.patch(
        f"{unified_data_endpoint}/{unified_data.document_id}/transformations",
        data=json.dumps(SerializedPreprocessedImageList.from_model(transformations).model_dump(by_alias=True)),
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_get_unified_data_by_document_id__success(client, unified_data, unified_data_service):
    unified_data_service.save_unified_data(unified_data)

    response = client.get(f"{unified_data_endpoint}/deprecated/{unified_data.document_id}")

    assert response.status_code == HTTPStatus.OK
    assert SerializedUnifiedData(**response.json()) == SerializedUnifiedData.from_model(unified_data)


def test_get_table_cells(client, unified_data, fake_unified_data_repository, fake_cell_repository):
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

    response = client.get(
        f"{unified_data_endpoint}/{unified_data.document_id}/tables/{table.id.value}/cells?firstRow=0&lastRow=100&firstColumn=0&lastColumn=100"
    )

    assert response.status_code == HTTPStatus.OK
    assert [SerializedCell.from_model(cell).model_dump(by_alias=True)] == response.json()
