import pytest
from deps_unified_data import ElementType

from deps_unifier.domain.exceptions import UnifiedDataNotFound
from deps_unifier.infrastructure.repositories.unified_data.queries import (
    UnifiedDataFilterObject,
)
from tests.data.repository_unified_data import (
    udata_dict_for_filtering,
    udata_for_filtering,
)


def test_find_by_filter__ptexts__filtered(unified_data_repository):
    filtering = UnifiedDataFilterObject(
        pos_text_blob_name=udata_dict_for_filtering["images"][0]["blob_name"],
        unified_data_types={ElementType.POSITIONAL_TEXT},
    )
    unified_data_repository.save(udata_for_filtering)
    expected_positional_texts = udata_for_filtering.positional_texts[:]
    expected_positional_texts.pop(1)
    res = unified_data_repository.find_by_filter(udata_for_filtering.document_id, filtering)

    assert res.tables == []
    assert res.images == []
    assert res.positional_texts == expected_positional_texts
    assert res.elements == expected_positional_texts


def test_find_by_filter__ptexts_images__filtered(unified_data_repository):
    filtering = UnifiedDataFilterObject(
        pos_text_blob_name=udata_dict_for_filtering["images"][0]["blob_name"],
        unified_data_types={ElementType.POSITIONAL_TEXT, ElementType.IMAGE},
    )
    unified_data_repository.save(udata_for_filtering)
    expected_positional_texts = udata_for_filtering.positional_texts[:]
    expected_positional_texts.pop(1)
    res = unified_data_repository.find_by_filter(udata_for_filtering.document_id, filtering)

    assert res.tables == []
    assert res.images == udata_for_filtering.images
    assert res.positional_texts == expected_positional_texts
    assert res.elements


def test_find_by_filter__ptexts_images_tables__filtered(unified_data_repository):
    filtering = UnifiedDataFilterObject(
        pos_text_blob_name=udata_dict_for_filtering["images"][0]["blob_name"],
    )
    unified_data_repository.save(udata_for_filtering)
    expected_positional_texts = udata_for_filtering.positional_texts[:]
    expected_positional_texts.pop(1)
    res = unified_data_repository.find_by_filter(udata_for_filtering.document_id, filtering)

    assert res.tables == udata_for_filtering.tables
    assert res.images == udata_for_filtering.images
    assert res.positional_texts == expected_positional_texts
    assert res.elements


def test_find_by_filter__full_udata__not_filtered(unified_data_repository):
    filtering = UnifiedDataFilterObject()
    unified_data_repository.save(udata_for_filtering)
    res = unified_data_repository.find_by_filter(udata_for_filtering.document_id, filtering)

    assert res.tables == udata_for_filtering.tables
    assert res.images == udata_for_filtering.images
    assert res.positional_texts == udata_for_filtering.positional_texts
    assert res.elements == udata_for_filtering.elements


def test_find_by_filter__empty_types__filtered(unified_data_repository):
    filtering = UnifiedDataFilterObject(unified_data_types=set())
    unified_data_repository.save(udata_for_filtering)
    res = unified_data_repository.find_by_filter(udata_for_filtering.document_id, filtering)

    assert res.tables == []
    assert res.images == []
    assert res.positional_texts == []
    assert res.elements == []


def test_find_by_filter__no_udata__not_found_error(unified_data_repository, document_id):
    filtering = UnifiedDataFilterObject()
    with pytest.raises(UnifiedDataNotFound):
        unified_data_repository.find_by_filter(document_id, filtering)
