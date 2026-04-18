import pytest

from deps_unifier.domain.exceptions import (
    AuthError,
    UnifiedDataForbiddenError,
    UnifiedDataNotFound,
)
from deps_unifier.infrastructure.access_management.context_vars import user
from deps_unifier.infrastructure.repositories.unified_data.queries import (
    UnifiedDataFilterObject,
)


def test_save__user_unset__auth_error(unified_data, unified_data_repository, set_this_user):
    user.reset(set_this_user)
    with pytest.raises(AuthError) as err:
        unified_data_repository.save(unified_data)
    assert str(err.value) == "User is not set"


def test_save__udata_exists_for_another_tenant__forbidden_error(
    unified_data, unified_data_repository, other_organisation_user
):
    unified_data_repository.save(unified_data)
    user.set(other_organisation_user)
    with pytest.raises(UnifiedDataForbiddenError) as err:
        unified_data_repository.save(unified_data)
    assert str(err.value) == f"Document with id {unified_data.document_id} belongs to another tenant"


def test_find__udata_exists_for_another_tenant__not_found_error(
    unified_data, unified_data_repository, other_organisation_user
):
    unified_data_repository.save(unified_data)
    user.set(other_organisation_user)
    with pytest.raises(UnifiedDataNotFound) as err:
        unified_data_repository.find(unified_data.document_id)
    assert str(err.value) == f"Unified data with {unified_data.document_id} document id not found"


def test_find_by_filter__udata_exists_for_another_tenant__not_found_error(
    unified_data, unified_data_repository, other_organisation_user
):
    unified_data_repository.save(unified_data)
    user.set(other_organisation_user)
    filtering = UnifiedDataFilterObject()
    with pytest.raises(UnifiedDataNotFound) as err:
        unified_data_repository.find_by_filter(unified_data.document_id, filtering)
    assert str(err.value) == f"Unified data with {unified_data.document_id} document id not found"


def test_delete__udata_exists_for_another_tenant__not_found_error(
    unified_data, unified_data_repository, other_organisation_user
):
    unified_data_repository.save(unified_data)
    user.set(other_organisation_user)
    with pytest.raises(UnifiedDataNotFound) as err:
        unified_data_repository.delete(unified_data.document_id)
    assert str(err.value) == f"Unified data with {unified_data.document_id} document id not found"
