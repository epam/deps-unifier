from uuid import uuid4

import pytest
from deps_message_flow.commands.consumer import CommandMessage
from deps_message_flow.events.subscriber.domain_event_envelope import (
    DomainEventEnvelope,
)
from deps_unified_data import ElementId, Table

from deps_unifier.infrastructure.access_management.context_vars import user
from deps_unifier.messaging.events import FileDeleted
from tests.fakes import FakeStorageService


@pytest.fixture(autouse=True)
def fake_file_storage(containers):
    with containers.datasources.storage_client.override(FakeStorageService()):
        yield containers.datasources.storage_client()


@pytest.fixture
def document_type_service(containers):
    return containers.document_type_service()


@pytest.fixture
def unified_data_service(containers):
    return containers.unified_data_service()


@pytest.fixture
def unified_data_service_mock(containers, mocker):
    with containers.unified_data_service.override(mocker.Mock(containers.unified_data_service.cls)) as uds:
        yield uds()


@pytest.fixture
def unification_service(containers):
    return containers.unification_service()


@pytest.fixture
def cell_service(containers):
    return containers.cell_service()


@pytest.fixture
def document_type_repository(repositories):
    yield repositories.document_type()


@pytest.fixture
def unified_data_repository(repositories):
    yield repositories.unified_data()


@pytest.fixture
def cell_repository(repositories):
    yield repositories.cell()


@pytest.fixture
def document_deleted_envelope(mocker):
    dee = mocker.Mock(DomainEventEnvelope)
    return dee


@pytest.fixture
def reference_layout_deleted_envelope(mocker):
    dee = mocker.Mock(DomainEventEnvelope)
    dee.event.reference_layout_id = uuid4().hex
    return dee


@pytest.fixture
def file_deleted_envelope(mocker, faker):
    dee = mocker.Mock(DomainEventEnvelope)
    dee.event = FileDeleted(id=uuid4().hex, path=faker.file_path())
    return dee


@pytest.fixture
def this_user():
    return dict(
        subject="Alex",
        groups=["this_organisation_name"],
        token="token",
        roles=["tester"],
        organisation="this_organisation_name",
    )


@pytest.fixture
def other_organisation_user():
    return dict(
        subject="Xael",
        groups=["other_organisation_name"],
        token="token",
        roles=["tester"],
        organisation="other_organisation_name",
    )


@pytest.fixture(autouse=True)
def set_this_user(this_user):
    token = user.set(this_user)
    yield token
    if user.get(None):
        user.reset(token)


@pytest.fixture
def table():
    return Table(ElementId(), 0)


@pytest.fixture
def perform_unification_command_message(mocker, document_id):
    cm = mocker.Mock(CommandMessage)
    cm.command.document_id = document_id
    cm.command.document_type_id = None
    cm.command.files = [uuid4().hex]
    cm.correlation_headers = {}
    return cm
