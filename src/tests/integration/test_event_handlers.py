import pytest

from deps_unifier.constants import COMMANDS_REPLIES_CHANNEL, DEFAULT_COMMAND_CHANNEL
from deps_unifier.domain.events import UnifyDocument
from deps_unifier.domain.exceptions import UnifiedDataNotFound
from deps_unifier.infrastructure.repositories import DocumentTypeRepository
from deps_unifier.messaging.handlers import (
    document_deleted_handler,
    file_deleted_handler,
    perform_unification_handler,
    reference_layout_deleted_handler,
)


def test_delete_udata__udata_exists__deleted(unified_data, unified_data_repository, document_deleted_envelope):
    document_deleted_envelope.event.document_id = unified_data.document_id
    unified_data_repository.save(unified_data)
    document_deleted_handler(document_deleted_envelope)
    with pytest.raises(UnifiedDataNotFound):
        unified_data_repository.find(unified_data.document_id)


def test_perform_unification_handler__document_type_unset__default_channel(
    perform_unification_command_message,
    command_producer,
):
    document_id = perform_unification_command_message.command.document_id
    files = perform_unification_command_message.command.files
    routing_info = perform_unification_command_message.correlation_headers

    perform_unification_handler(perform_unification_command_message)

    command_producer.send.assert_called_once_with(
        DEFAULT_COMMAND_CHANNEL,
        UnifyDocument(
            document_id=document_id,
            files=files,
        ),
        COMMANDS_REPLIES_CHANNEL,
        headers={"routing_info": routing_info},
    )


def test_perform_unification_handler__document_type_set__document_type_channel(
    perform_unification_command_message,
    document_type_repository: DocumentTypeRepository,
    test_document_type,
    command_producer,
):
    command_channel = "command_channel"
    test_document_type.attach_command_channel(command_channel)
    document_type_repository.save(test_document_type)
    perform_unification_command_message.command.document_type_id = test_document_type.id.id
    document_id = perform_unification_command_message.command.document_id
    files = perform_unification_command_message.command.files
    routing_info = perform_unification_command_message.correlation_headers

    perform_unification_handler(perform_unification_command_message)

    command_producer.send.assert_called_once_with(
        command_channel,
        UnifyDocument(
            document_id=document_id,
            files=files,
        ),
        COMMANDS_REPLIES_CHANNEL,
        headers={"routing_info": routing_info},
    )


def test_reference_layout_deleted_handler__ok(reference_layout_deleted_envelope, unified_data_service_mock):
    reference_layout_id = reference_layout_deleted_envelope.event.reference_layout_id
    unified_data_service_mock.delete_unified_data.return_value = None

    reference_layout_deleted_handler(reference_layout_deleted_envelope)

    unified_data_service_mock.delete_unified_data.assert_called_once_with(reference_layout_id)


def test_file_deleted_handler__ok(file_deleted_envelope, unified_data_service_mock):
    file_id = file_deleted_envelope.event.id
    unified_data_service_mock.delete_unified_data.return_value = None

    file_deleted_handler(file_deleted_envelope)

    unified_data_service_mock.delete_unified_data.assert_called_once_with(file_id)
