import contextlib
import logging
from typing import Optional

from dependency_injector.wiring import Provide, inject
from deps_message_flow.commands.common import (
    CommandReplyOutcome,
    ReplyMessageHeaders,
    make_message_for_command,
)
from deps_message_flow.commands.consumer import (
    CommandHandlerReplyBuilder,
    CommandMessage,
)
from deps_message_flow.events.mappers.json_mapper import JsonMapper
from deps_message_flow.events.subscriber.domain_event_envelope import (
    DomainEventEnvelope,
)
from deps_message_flow.messaging.common import IMessage
from deps_message_flow.sagas.participant import make_routing_info

from deps_unifier.application import (
    CellService,
    DocumentTypeService,
    UnifiedDataService,
)
from deps_unifier.containers import Containers
from deps_unifier.domain.events import (
    DeleteCells,
    PerformUnification,
    PerformUnificationReply,
)
from deps_unifier.domain.exceptions import BusinessException, NotFoundError
from deps_unifier.domain.interfaces import IUnificationService

from .error_type import ErrorType

logger = logging.getLogger(__name__)


def is_command_successful(command_message: CommandMessage) -> bool:
    return (
        command_message.message.get_required_header(ReplyMessageHeaders.REPLY_OUTCOME)
        == CommandReplyOutcome.SUCCESS.name
    )


def unifier_plugin_attached_handler(
    dee: DomainEventEnvelope,
    application: DocumentTypeService = Provide[Containers.document_type_service],
) -> None:
    application.attach_unifier_plugin(dee.event.document_type, dee.event.command_channel)


@inject
def document_type_created_handler(
    dee: DomainEventEnvelope,
    application: DocumentTypeService = Provide[Containers.document_type_service],
) -> None:
    application.save_document_type(dee.event.document_type, dee.event.tenant)


@inject
def get_document_types_reply_handler(  # noqa: WPS463
    command_message: CommandMessage,
    application: DocumentTypeService = Provide[Containers.document_type_service],
):
    if is_command_successful(command_message):
        document_types = command_message.command.document_types
        application.save_document_types(document_types)
    else:
        logger.error(f"Failed to get document types. Command headers: {command_message.message.headers}")


@inject
def document_deleted_handler(
    dee: DomainEventEnvelope,
    application: UnifiedDataService = Provide[Containers.unified_data_service],
) -> None:
    application.delete_unified_data(dee.event.document_id)


@inject
def file_deleted_handler(
    dee: DomainEventEnvelope,
    application: UnifiedDataService = Provide[Containers.unified_data_service],
) -> None:
    application.delete_unified_data(dee.event.id)


@inject
def perform_unification_handler(
    command_message: CommandMessage,
    unification_service: IUnificationService = Provide[Containers.unification_service],
) -> Optional[list[IMessage]]:
    command: PerformUnification = command_message.command
    error_type = None
    error_message = None
    try:
        unification_service.unify(
            command.document_id,
            command.files,
            command.document_type_id,
            make_routing_info(command_message),
        )
    except BusinessException as e:
        error_type, error_message = ErrorType.BUSINESS, str(e)
    except Exception as e:
        error_type, error_message = ErrorType.SYSTEM, str(e)
    if error_type is not None:
        logger.error("Failed to perform unification!\nReason: %s" % error_message)
        reply = PerformUnificationReply(error_type, error_message)
        reply_command_message = make_message_for_command(
            channel="NONE",
            payload=JsonMapper().serialize(reply),
            command_type=reply.__class__.__name__,
            reply_to="NONE",
        )
        return [CommandHandlerReplyBuilder.with_success(reply_command_message)]


@inject
def document_type_deleted_handler(
    dee: DomainEventEnvelope,
    document_type_service: DocumentTypeService = Provide[Containers.document_type_service],
) -> None:
    with contextlib.suppress(NotFoundError):
        document_type_service.delete_document_type(
            document_type_id=dee.event.document_type,
            tenant_id=dee.event.tenant,
        )


@inject
def delete_cells_handler(
    command_message: CommandMessage,
    cell_service: CellService = Provide[Containers.cell_service],
) -> None:
    command: DeleteCells = command_message.command
    cell_service.delete(table_ids=command.table_ids)


@inject
def reference_layout_deleted_handler(
    dee: DomainEventEnvelope,
    application: UnifiedDataService = Provide[Containers.unified_data_service],
) -> None:
    application.delete_unified_data(dee.event.reference_layout_id)
