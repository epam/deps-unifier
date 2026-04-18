import pytest

from deps_unifier.domain.exceptions import UnifiedDataNotFound
from tests.data.repository_unified_data import full_udata, udata_with_image


def test_save__udata_not_exists__created(unified_data, unified_data_repository):
    unified_data_repository.save(unified_data)
    res = unified_data_repository.find(unified_data.document_id)

    assert unified_data == res
    assert unified_data.tables == res.tables
    assert unified_data.images == res.images
    assert unified_data.positional_texts == res.positional_texts
    assert unified_data.order == res.order
    assert res._events == []


def test_save_udata_exists__updated(unified_data_repository):
    unified_data_repository.save(full_udata)
    unified_data_repository.save(udata_with_image)
    res = unified_data_repository.find(full_udata.document_id)

    assert udata_with_image == res
    assert udata_with_image.tables == res.tables
    assert udata_with_image.images == res.images
    assert udata_with_image.positional_texts == res.positional_texts
    assert udata_with_image.order == res.order


def test_find__udata_not_exists__not_found_error(unified_data_repository, document_id):
    with pytest.raises(UnifiedDataNotFound):
        unified_data_repository.find(document_id)


def test_delete__udata_exists__deleted(unified_data, unified_data_repository):
    unified_data_repository.save(unified_data)
    unified_data_repository.find(unified_data.document_id)
    unified_data_repository.delete(unified_data.document_id)

    with pytest.raises(UnifiedDataNotFound):
        unified_data_repository.find(unified_data.document_id)


def test_delete__udata_not_exists__not_found_error(unified_data, unified_data_repository, document_id):
    with pytest.raises(UnifiedDataNotFound):
        unified_data_repository.delete(document_id)
