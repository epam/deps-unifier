import pytest
from deps_unified_data import IUnifiedDataRepository, UnifiedData

from deps_unifier.application import UnifiedDataService
from deps_unifier.constants import (
    COMMANDS_CHANNEL,
    COMMANDS_REPLIES_CHANNEL,
    DOCUMENTS_EXCHANGER,
)
from deps_unifier.domain.exceptions import UnifiedDataNotFound


def test_delete_unified_data(
    unified_data: UnifiedData,
    unified_data_service: UnifiedDataService,
    fake_unified_data_repository: IUnifiedDataRepository,
):
    fake_unified_data_repository.save(unified_data)

    unified_data_service.delete_unified_data(unified_data.document_id)

    with pytest.raises(UnifiedDataNotFound):
        fake_unified_data_repository.find(unified_data.document_id)

    channel, command, reply_to = unified_data_service._command_producer.send.call_args.args

    assert channel == COMMANDS_CHANNEL
    assert [table.id.value for table in unified_data.tables] == command.table_ids
    assert reply_to == COMMANDS_REPLIES_CHANNEL

    destination, aggregate_id, events = unified_data_service._domain_event_publisher.publish.call_args.args

    assert destination == DOCUMENTS_EXCHANGER
    assert [image.blob_name for image in unified_data.images] == events[0].file_paths
    assert aggregate_id == str(unified_data.document_id)
