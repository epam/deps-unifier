import pytest
from deps_unified_data import ElementType

from deps_unifier.infrastructure.repositories.unified_data.queries import (
    UnifiedDataFilterObject,
)


def test_udata_filter_object__created():
    assert UnifiedDataFilterObject()


def test_udata_filter_object__blob_name_and_ptext_type__created():
    assert UnifiedDataFilterObject(pos_text_blob_name="blob_name", unified_data_types={ElementType.POSITIONAL_TEXT})


def test_udata_filter_object__only_blob_name__created():
    assert UnifiedDataFilterObject(pos_text_blob_name="blob_name")


def test_udata_filter_object__blob_name_without_ptext_type__run_time_error():
    with pytest.raises(RuntimeError):
        UnifiedDataFilterObject(pos_text_blob_name="blob_name", unified_data_types=set())
