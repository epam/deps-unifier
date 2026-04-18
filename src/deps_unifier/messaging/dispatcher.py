import logging

from deps_message_flow.commands.consumer import (
    CommandDispatcher,
    CommandHandlersBuilder,
)
from deps_message_flow.events.subscriber import (
    DomainEventDispatcher,
    DomainEventHandlersBuilder,
)
from deps_message_flow.messaging.consumer import IMessageConsumer
from deps_message_flow.messaging.producer import IMessageProducer

from deps_unifier.constants import (
    COMMANDS_CHANNEL,
    COMMANDS_QUEUE,
    COMMANDS_REPLIES_CHANNEL,
    DOCUMENT_TYPE_EXCHANGER,
    DOCUMENTS_EXCHANGER,
    FILE_EXCHANGER,
    QUEUE,
    REFERENCE_LAYOUT_EXCHANGER,
    SERVICE_CHANNEL,
)
from deps_unifier.domain.events import (
    DeleteCells,
    DocumentDeleted,
    DocumentTypeCreated,
    DocumentTypeDeleted,
    GetDocumentTypesReply,
    PerformUnification,
    ReferenceLayoutDeleted,
    UnifierPluginAttached,
)

from .events import FileDeleted

_logger = logging.getLogger(__name__)


def make_message_dispatcher(subscriber: IMessageConsumer, producer: IMessageProducer) -> IMessageConsumer:
    from deps_unifier.messaging.handlers import (  # noqa: WPS433
        delete_cells_handler,
        document_deleted_handler,
        document_type_created_handler,
        document_type_deleted_handler,
        file_deleted_handler,
        get_document_types_reply_handler,
        perform_unification_handler,
        reference_layout_deleted_handler,
        unifier_plugin_attached_handler,
    )

    events_handlers = (
        DomainEventHandlersBuilder.for_aggregate_type(DOCUMENT_TYPE_EXCHANGER)
        .on_event(UnifierPluginAttached, unifier_plugin_attached_handler)
        .on_event(DocumentTypeCreated, document_type_created_handler)
        .on_event(DocumentTypeDeleted, document_type_deleted_handler)
        .and_for_aggregate_type(DOCUMENTS_EXCHANGER)
        .on_event(DocumentDeleted, document_deleted_handler)
        .and_for_aggregate_type(FILE_EXCHANGER)
        .on_event(FileDeleted, file_deleted_handler)
        .and_for_aggregate_type(REFERENCE_LAYOUT_EXCHANGER)
        .on_event(ReferenceLayoutDeleted, reference_layout_deleted_handler)
        .for_queue(QUEUE)
        .build()
    )

    commands_handlers = (
        CommandHandlersBuilder.from_channel(COMMANDS_REPLIES_CHANNEL)
        .on_message(GetDocumentTypesReply, get_document_types_reply_handler)
        .and_from_channel(SERVICE_CHANNEL)
        .on_message(PerformUnification, perform_unification_handler)
        .and_from_channel(COMMANDS_CHANNEL)
        .on_message(DeleteCells, delete_cells_handler)
        .for_queue(COMMANDS_QUEUE)
        .build()
    )

    ded = DomainEventDispatcher(events_handlers, subscriber)
    ded.initialize()

    cd = CommandDispatcher(commands_handlers, subscriber, producer)
    cd.initialize()

    _logger.info("Start consuming...")

    return subscriber
