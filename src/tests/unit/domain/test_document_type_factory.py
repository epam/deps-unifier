from deps_unifier.constants import DEFAULT_COMMAND_CHANNEL
from deps_unifier.domain.model.document_type_factory import DocumentTypeFactory


def test_document_type_builder(test_id, test_tenant, test_command_channel, test_document_type):
    assert test_document_type.id.id == test_id
    assert test_document_type.tenant.id == test_tenant
    assert (
        test_document_type.command_channel.name is not None
        and test_document_type.command_channel.name == DEFAULT_COMMAND_CHANNEL
    )
