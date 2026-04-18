import pytest

from deps_unifier.constants import DEFAULT_COMMAND_CHANNEL
from deps_unifier.domain.exceptions import NotFoundError


def test_attach_unifier_plugin__doc_type_exists__successful(
    document_type_service, test_document_type, fake_document_type_repository
):
    fake_document_type_repository.save(test_document_type)
    doc_type_id = test_document_type.id.id
    new_command_channel = "korzhik_channel"
    document_type_service.attach_unifier_plugin(document_type_id=doc_type_id, command_channel=new_command_channel)
    changed_doc_type = fake_document_type_repository.get(doc_type_id)
    assert changed_doc_type.command_channel.name == new_command_channel


def test_attach_unifier_plugin__doc_type_doesnt_exists__no_errors(document_type_service, test_document_type):
    document_type_service.attach_unifier_plugin(document_type_id=test_document_type.id.id, command_channel="aquastic")


def test_save_document_type__doc_type_doesnt_exists__successful(document_type_service, fake_document_type_repository):
    new_doc_type = {"document_type_id": "abvgdejka", "tenant_id": "idididid"}
    document_type_service.save_document_type(**new_doc_type)
    created_doc_type = fake_document_type_repository.get(new_doc_type["document_type_id"])
    assert new_doc_type["document_type_id"] == created_doc_type.id.id
    assert new_doc_type["tenant_id"] == created_doc_type.tenant.id
    assert created_doc_type.command_channel.name == DEFAULT_COMMAND_CHANNEL


def test_save_document_type__doc_type_exists__no_errors(document_type_service):
    doc_type = {"document_type_id": "abvgdejka", "tenant_id": "idididid"}
    document_type_service.save_document_type(**doc_type)
    document_type_service.save_document_type(**doc_type)


def test_save_document_types(document_type_service, fake_document_type_repository, test_id, test_tenant):
    document_types_command = [{"document_type": test_id, "tenant": test_tenant, "command_channel": "command_channel"}]
    document_type_service.save_document_types(document_types_command)

    for doc_type in document_types_command:
        result = fake_document_type_repository.get(doc_type["document_type"])
        assert doc_type["command_channel"] == result.command_channel.name
        assert doc_type["document_type"] == result.id.id
        assert doc_type["tenant"] == result.tenant.id


def test_save_document_types_empty_channel(document_type_service, fake_document_type_repository, test_document_type):
    document_types_command = [
        {"document_type": test_document_type.id.id, "tenant": test_document_type.tenant.id, "command_channel": None}
    ]
    document_type_service.save_document_types(document_types_command)

    result = fake_document_type_repository.get(test_document_type.id.id)
    assert test_document_type == result


def test_unify_document(unification_service, fake_document_type_repository, test_document_type):
    fake_document_type_repository.save(test_document_type)
    document_id, files = 1, ["1.pdf", "2.png"]

    unification_service.unify(document_id, files, test_document_type.id.id)


def test_delete_document_type__success(document_type_service, fake_document_type_repository, test_document_type):
    fake_document_type_repository.save(test_document_type)
    document_type_service.delete_document_type(test_document_type.id.id, test_document_type.tenant.id)

    remained_document_type = fake_document_type_repository.get(test_document_type.id.id)

    assert remained_document_type is None


def test_delete_document_type__not_found(document_type_service, test_document_type):
    with pytest.raises(NotFoundError):
        document_type_service.delete_document_type(test_document_type.id.id, test_document_type.tenant.id)
