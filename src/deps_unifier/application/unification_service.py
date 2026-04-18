from typing import Any, Optional

from deps_message_flow.commands.producer import CommandProducer

from deps_unifier.constants import COMMANDS_REPLIES_CHANNEL
from deps_unifier.domain.events import UnifyContainerDocument, UnifyDocument
from deps_unifier.domain.exceptions import NotFoundError
from deps_unifier.domain.interfaces import IUnificationService
from deps_unifier.domain.model import CommandChannel
from deps_unifier.infrastructure.repositories import DocumentTypeRepository

from .utils import UnificationFiles

__all__ = ["UnificationService"]


class UnificationService(IUnificationService):
    def __init__(
        self,
        container_document_extensions: set[str],
        command_producer: CommandProducer,
        document_type_repository: DocumentTypeRepository,
    ):
        self._container_document_extensions = container_document_extensions
        self._command_producer = command_producer
        self._document_type_repository = document_type_repository

    def unify(
        self,
        document_id: str,
        files: list[str],
        document_type_id: Optional[str],
        extra_headers: Optional[dict[str, Any]] = None,
    ) -> None:
        unification_files = UnificationFiles(
            file_paths=files,
            container_document_extensions=self._container_document_extensions,
        )

        command_channel = self._find_command_channel(document_type_id)
        headers = extra_headers if extra_headers is not None else {}

        if unification_files.is_container:
            self._command_producer.send(
                command_channel.name,
                UnifyContainerDocument(
                    document_id=document_id,
                    file_path=unification_files.first_file_path,
                ),
                COMMANDS_REPLIES_CHANNEL,
                headers=headers,
            )

        else:
            self._command_producer.send(
                command_channel.name,
                UnifyDocument(
                    document_id=document_id,
                    files=files,
                ),
                COMMANDS_REPLIES_CHANNEL,
                headers=headers,
            )

    def _find_command_channel(self, document_type_id: Optional[str]) -> CommandChannel:
        if document_type_id is None:
            return CommandChannel()

        document_type = self._document_type_repository.get(document_type_id)
        if not document_type:
            raise NotFoundError(f"Document type with id = {document_type_id} does not exist")
        return document_type.command_channel
