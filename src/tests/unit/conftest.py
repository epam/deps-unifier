import pytest

from tests.fakes import (
    FakeCellRepository,
    FakeDocumentTypeRepository,
    FakeUnifiedDataRepository,
)


@pytest.fixture
def postgres_datasource_mock(mocker, containers):
    mock = mocker.Mock(containers.datasources.postgres_datasource())
    containers.datasources.postgres_datasource.override(mock)

    yield mock

    containers.datasources.postgres_datasource.reset_override()


@pytest.fixture
def unification_service(containers):
    return containers.unification_service()


@pytest.fixture
def document_type_service(containers):
    return containers.document_type_service()


@pytest.fixture
def unified_data_service(containers):
    return containers.unified_data_service()


@pytest.fixture
def cell_service(containers):
    return containers.cell_service()


@pytest.fixture(autouse=True)
def fake_document_type_repository(repositories):
    with repositories.document_type.override(FakeDocumentTypeRepository()):
        yield repositories.document_type()


@pytest.fixture(autouse=True)
def fake_unified_data_repository(repositories):
    with repositories.unified_data.override(FakeUnifiedDataRepository()):
        yield repositories.unified_data()


@pytest.fixture(autouse=True)
def fake_cell_repository(repositories):
    with repositories.cell.override(FakeCellRepository()):
        yield repositories.cell()
