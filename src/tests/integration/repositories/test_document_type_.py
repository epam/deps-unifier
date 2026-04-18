import pytest

from deps_unifier.domain.exceptions import DocumentTypeExists


def test_save__new_doc_type__successful(document_type_repository, test_id, test_document_type):
    document_type_repository.save(test_document_type)
    saved_doc_type = document_type_repository.get(test_id)

    assert saved_doc_type == test_document_type


def test_save__existing_doc_type__raise_error(document_type_repository, test_document_type):
    document_type_repository.save(test_document_type)
    with pytest.raises(DocumentTypeExists):
        document_type_repository.save(test_document_type)


def test_save__attach_command_channel__doc_type_exists__successful(document_type_repository, test_document_type):
    new_commnad_channel = "uwaga_channel"
    document_type_repository.save(test_document_type)
    test_document_type.attach_command_channel(new_commnad_channel)
    document_type_repository.update(test_document_type)
    changed_doc_type = document_type_repository.get(test_document_type.id.id)

    assert changed_doc_type.command_channel.name == new_commnad_channel


def test_save_all(document_type_repository, test_document_type):
    command_channel = "command_channel"
    document_type_repository.save_all([test_document_type])
    test_document_type.attach_command_channel(command_channel)
    document_type_repository.save_all([test_document_type])

    changed_doc_type = document_type_repository.get(test_document_type.id.id)
    assert changed_doc_type.command_channel.name == command_channel
