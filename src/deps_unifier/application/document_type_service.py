import logging
from typing import Any

from deps_message_flow.commands.producer import CommandProducer

from deps_unifier.constants import COMMANDS_CHANNEL, COMMANDS_REPLIES_CHANNEL
from deps_unifier.domain.events import GetDocumentTypes
from deps_unifier.domain.exceptions import DocumentTypeExists
from deps_unifier.domain.model.document_type_factory import DocumentTypeFactory
from deps_unifier.infrastructure.repositories import DocumentTypeRepository

__all__ = ["DocumentTypeService"]


class DocumentTypeService:
    def __init__(
        self,
        command_producer: CommandProducer,
        document_type_repository: DocumentTypeRepository,
    ) -> None:
        self._command_producer = command_producer
        self._document_type_repository = document_type_repository

        self._logger = logging.getLogger(self.__class__.__name__)

    def initialize(self):
        self._command_producer.send(
            COMMANDS_CHANNEL,
            GetDocumentTypes(),
            COMMANDS_REPLIES_CHANNEL,
        )
        self._logger.info("Command GetDocumentTypes sent")

    def save_document_type(self, document_type_id: str, tenant_id: str) -> None:
        document_type = DocumentTypeFactory.create(document_type_id, tenant_id)
        try:
            self._document_type_repository.save(document_type)
            self._logger.info(f"Document_type with id {document_type_id} saved successfully.")
        except DocumentTypeExists as err:
            self._logger.error(str(err))

    def save_document_types(self, document_types: list[dict[str, Any]]) -> None:
        doc_types_entities = []
        for doc_type in document_types:
            document_type = DocumentTypeFactory.create(doc_type["document_type"], doc_type["tenant"])
            if doc_type.get("command_channel"):
                document_type.attach_command_channel(doc_type.get("command_channel"))
            doc_types_entities.append(document_type)

        self._document_type_repository.save_all(doc_types_entities)
        self._logger.info("Document types updated successfully")

    def attach_unifier_plugin(self, document_type_id: str, command_channel: str) -> None:
        document_type = self._document_type_repository.get(document_type_id)
        if document_type:
            updated_document_type = document_type.attach_command_channel(command_channel)
            self._document_type_repository.update(updated_document_type)
            self._logger.info(f"Unifier plugin attached to document type {document_type_id}")
        else:
            self._logger.error(f"Document type with id {document_type_id} doesn't exists.")

    def delete_document_type(self, document_type_id: str, tenant_id: str) -> None:
        document_type = self._document_type_repository.find_by_id_for_tenant(
            document_type_id=document_type_id,
            tenant_id=tenant_id,
        )

        self._document_type_repository.delete(document_type)
