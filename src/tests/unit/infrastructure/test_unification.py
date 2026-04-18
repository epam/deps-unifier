import pytest

from deps_unifier.domain.events import UnifyContainerDocument, UnifyDocument
from deps_unifier.domain.exceptions import (
    NoFilePathProvided,
    NotFoundError,
    TooManyFilePathsProvided,
)


def test_find_command_channel(unification_service, fake_document_type_repository, test_document_type):
    fake_document_type_repository.save(test_document_type)
    result = unification_service._find_command_channel(test_document_type.id.id)

    assert result == test_document_type.command_channel


def test_find_command_channel_not_found(unification_service, test_document_type):
    with pytest.raises(NotFoundError):
        unification_service._find_command_channel(test_document_type.id.id)


def test_unify_success(unification_service, fake_document_type_repository, test_document_type):
    fake_document_type_repository.save(test_document_type)
    document_id, files = 1, ["1.pdf", "2.png"]

    unification_service.unify(document_id, files, test_document_type.id.id)

    channel, command, reply_to = unification_service._command_producer.send.call_args.args

    assert isinstance(command, UnifyDocument)
    assert command.document_id == document_id
    assert command.files == files


def test_unify_container_success(
    unification_service,
    fake_document_type_repository,
    test_document_type,
):
    fake_document_type_repository.save(test_document_type)
    document_id, files = 1, ["1.eml"]

    unification_service.unify(document_id, files, test_document_type.id.id)

    channel, command, reply_to = unification_service._command_producer.send.call_args.args

    assert isinstance(command, UnifyContainerDocument)
    assert command.file_path == files[0]
    assert command.document_id == document_id


def test_unify__files_not_provided__failure(unification_service, fake_document_type_repository, test_document_type):
    fake_document_type_repository.save(test_document_type)
    document_id, files = 1, []

    with pytest.raises(NoFilePathProvided):
        unification_service.unify(document_id, files, test_document_type.id.id)


def test_unify__too_many_files_provided__failure(
    unification_service, fake_document_type_repository, test_document_type
):
    fake_document_type_repository.save(test_document_type)
    document_id, files = 1, ["1.msg", "2.msg"]

    with pytest.raises(TooManyFilePathsProvided):
        unification_service.unify(document_id, files, test_document_type.id.id)
