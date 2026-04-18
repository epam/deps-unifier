import pytest

from deps_unifier.infrastructure.repositories.mappers import DocumentTypeMapper
from deps_unifier.infrastructure.repositories.unified_data import UnifiedDataMapper
from tests.data.repository_unified_data import (
    full_udata,
    full_udata_dict,
    udata_dict_with_image,
    udata_dict_with_ptext_bbox,
    udata_dict_with_ptext_without_image_id,
    udata_dict_with_ptext_word,
    udata_dict_with_table_sell_with_value,
    udata_dict_with_table_sell_without_value,
    udata_dict_with_table_without_coordinates,
    udata_dict_with_table_without_name,
    udata_dict_with_transformed_image,
)


@pytest.fixture(
    params=(
        udata_dict_with_image,
        udata_dict_with_transformed_image,
        udata_dict_with_ptext_word,
        udata_dict_with_ptext_bbox,
        udata_dict_with_ptext_without_image_id,
        udata_dict_with_table_sell_without_value,
        udata_dict_with_table_sell_with_value,
        udata_dict_with_table_without_coordinates,
        udata_dict_with_table_without_name,
        full_udata_dict,
    )
)
def udata_dict(request):
    return request.param


def test_document_type_mapper__to_dict(test_document_type):
    excpected_result = {
        "id": test_document_type.id.id,
        "tenant": test_document_type.tenant.id,
        "command_channel": test_document_type.command_channel.name,
    }
    result = DocumentTypeMapper.to_dict(test_document_type)
    assert excpected_result == result


def test_document_type_mapper__from_dict(test_document_type):
    doc_type = {
        "id": test_document_type.id.id,
        "tenant": test_document_type.tenant.id,
        "command_channel": test_document_type.command_channel.name,
    }
    result = DocumentTypeMapper.from_dict(doc_type)
    assert test_document_type == result


def test_udata_mapper__to_from_dict(udata_dict):
    udata = UnifiedDataMapper.from_dict(udata_dict)
    res = UnifiedDataMapper.to_dict(udata)

    assert udata_dict == res


def test_udata_mapper__to_from_json():
    udata_json = UnifiedDataMapper.to_json(full_udata)
    res = UnifiedDataMapper.from_json(udata_json)

    assert full_udata == res
    assert full_udata.tables == res.tables
    assert full_udata.images == res.images
    assert full_udata.positional_texts == res.positional_texts
    assert full_udata.order == res.order
