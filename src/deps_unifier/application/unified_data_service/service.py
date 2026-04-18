import logging

from deps_message_flow.commands.producer import CommandProducer
from deps_message_flow.events.publisher import DomainEventPublisher
from deps_unified_data.model import ElementType, UnifiedData

from deps_unifier.constants import (
    COMMANDS_CHANNEL,
    COMMANDS_REPLIES_CHANNEL,
    DOCUMENTS_EXCHANGER,
)
from deps_unifier.domain.events import DeleteCells, DeleteFiles
from deps_unifier.domain.exceptions import UnifiedDataNotFound, UnifiedImageNotFound
from deps_unifier.infrastructure.repositories import UnifiedDataRepository
from deps_unifier.infrastructure.repositories.unified_data.queries import (
    UnifiedDataFilterObject,
)

from .preprocessed_images import PreprocessedImages

__all__ = ["UnifiedDataService"]


class UnifiedDataService:
    def __init__(
        self,
        unified_data_repository: UnifiedDataRepository,
        command_producer: CommandProducer,
        domain_event_publisher: DomainEventPublisher,
    ) -> None:
        self._unified_data_repository = unified_data_repository

        self._command_producer = command_producer
        self._domain_event_publisher = domain_event_publisher

        self._logger = logging.getLogger(self.__class__.__name__)

    def delete_unified_data(self, document_id: str) -> None:
        try:
            unified_data = self._unified_data_repository.find(document_id)

            self._unified_data_repository.delete(document_id)

            self._delete_images(unified_data)
            self._delete_tables(unified_data)
        except UnifiedDataNotFound as err:
            self._logger.error(str(err))

    def save_unified_data(self, unified_data: UnifiedData) -> UnifiedData:
        return self._unified_data_repository.save(unified_data=unified_data)

    def find_unified_data_by_filter(self, document_id: str, filtering: UnifiedDataFilterObject) -> UnifiedData:
        return self._unified_data_repository.find_by_filter(document_id=document_id, filtering=filtering)

    def apply_transformations(self, document_id, preprocessed_images: PreprocessedImages) -> None:
        unified_data = self._unified_data_repository.find(document_id)

        for image in preprocessed_images.images:
            try:
                unified_image = unified_data.get_element_by(image.original_image_id, ElementType.IMAGE)
            except LookupError:
                raise UnifiedImageNotFound(f"Unified image with id `{image.original_image_id}` not found")
            (
                unified_data.image_builder.from_image(
                    image=unified_image,
                )
                .with_blob(blob_name=image.blob_name)
                .with_shape(width=image.width, height=image.height)
                .with_applied_transformation(
                    name=preprocessed_images.transformation.name,
                    args=preprocessed_images.transformation.parameters.args,
                    kwargs=preprocessed_images.transformation.parameters.kwargs,
                )
                .build()
            )

        self.save_unified_data(unified_data)

    def _delete_images(self, unified_data: UnifiedData) -> None:
        self._domain_event_publisher.publish(
            DOCUMENTS_EXCHANGER,
            str(unified_data.document_id),
            [DeleteFiles(file_paths=[image.blob_name for image in unified_data.images])],
        )

    def _delete_tables(self, unified_data: UnifiedData) -> None:
        self._command_producer.send(
            COMMANDS_CHANNEL,
            DeleteCells(table_ids=[table.id.value for table in unified_data.tables]),
            COMMANDS_REPLIES_CHANNEL,
        )
