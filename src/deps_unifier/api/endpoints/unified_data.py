from http import HTTPStatus
from typing import Generator, List, Optional

from dependency_injector.wiring import Provide, inject
from deps_unified_data.model import ElementType
from deps_unified_data.serializers import (
    SerializedCell,
    SerializedTable,
    SerializedUnifiedData,
)
from fastapi import APIRouter, Depends, Query, Response
from starlette.responses import StreamingResponse

from deps_unifier.api.endpoint_marker import MarkerRoute
from deps_unifier.api.endpoint_visibility import Visibility
from deps_unifier.api.serializers import SerializedPreprocessedImageList
from deps_unifier.application import CellService, UnifiedDataService  # type: ignore
from deps_unifier.containers import Containers
from deps_unifier.infrastructure.repositories.unified_data.queries import (
    UnifiedDataFilterObject,
)

unified_data_router = APIRouter(prefix="/unified_data", tags=["Unified Data"], route_class=MarkerRoute)


@unified_data_router.get(
    "/{document_id}",
    response_model=SerializedUnifiedData,
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def find_unified_data_by_document_id(
    document_id: str,
    pos_text_blob_name: str = "",
    unified_data_types: Optional[List[ElementType]] = Query(default=None),
    unified_data_service: UnifiedDataService = Depends(Provide[Containers.unified_data_service]),
):
    filtering = UnifiedDataFilterObject(
        unified_data_types=set(unified_data_types) if unified_data_types else None,
        pos_text_blob_name=pos_text_blob_name,
    )
    unified_data = unified_data_service.find_unified_data_by_filter(document_id=str(document_id), filtering=filtering)

    return SerializedUnifiedData.from_model(unified_data)


def stream_table_cells(
    document_id: str,
    table: SerializedTable,
    cell_service: CellService,
    bound: int = 1000,
) -> Generator[str, None, None]:
    yield "["
    for first_row in range(0, table.max_row, bound):
        last_row = min(first_row + bound - 1, table.max_row - 1)
        for first_column in range(0, table.max_column, bound):
            last_column = min(first_column + bound - 1, table.max_column - 1)
            cells = cell_service.find_cells(
                document_id,
                table_id=table.id,
                column_span=(first_column, last_column),
                row_span=(first_row, last_row),
            )
            yield ",".join(SerializedCell.from_model(cell).json(by_alias=True) for cell in cells)
            if last_row < table.max_row - 1 or last_column < table.max_column - 1:
                yield ","
    yield "]"


def stream_unified_data(
    unified_data: SerializedUnifiedData,
    cell_service: CellService,
) -> Generator[str, None, None]:
    yield f'{{"documentId": "{unified_data.document_id}", "elements": ['
    elements_count = len(unified_data.elements)
    for index, element in enumerate(unified_data.elements, start=1):
        yield element.json(by_alias=True)[:-1]
        if isinstance(element, SerializedTable):
            yield ',"cells":'
            yield from stream_table_cells(unified_data.document_id, element, cell_service)

        yield "}"
        if index < elements_count:
            yield ","

    yield "]}"


@unified_data_router.get(
    "/deprecated/{document_id}",
    response_model=SerializedUnifiedData,
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def get_unified_data_by_document_id(
    document_id: str,
    pos_text_blob_name: str = "",
    unified_data_types: Optional[List[ElementType]] = Query(default=None),
    unified_data_service: UnifiedDataService = Depends(Provide[Containers.unified_data_service]),
    cell_service: CellService = Depends(Provide[Containers.cell_service]),
):
    filtering = UnifiedDataFilterObject(
        unified_data_types=set(unified_data_types) if unified_data_types else None,
        pos_text_blob_name=pos_text_blob_name,
    )
    unified_data = SerializedUnifiedData.from_model(
        unified_data_service.find_unified_data_by_filter(document_id=str(document_id), filtering=filtering),
    )

    return StreamingResponse(stream_unified_data(unified_data, cell_service), media_type="application/json")


@unified_data_router.put(
    "/upsert-data",
    response_model=SerializedUnifiedData,
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def save_unified_data(
    unified_data: SerializedUnifiedData,
    unified_data_service: UnifiedDataService = Depends(Provide[Containers.unified_data_service]),
):
    return SerializedUnifiedData.from_model(
        unified_data_service.save_unified_data(unified_data=SerializedUnifiedData.to_model(unified_data)),
    )


@unified_data_router.patch(
    "/{document_id}/transformations",
    status_code=HTTPStatus.NO_CONTENT,
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def apply_transformations(
    document_id: str,
    preprocessed_images: SerializedPreprocessedImageList,
    unified_data_service: UnifiedDataService = Depends(Provide[Containers.unified_data_service]),
):
    unified_data_service.apply_transformations(
        document_id=str(document_id),
        preprocessed_images=preprocessed_images.to_model(),
    )
    return Response(status_code=HTTPStatus.NO_CONTENT.value)


@unified_data_router.get(
    "/{document_id}/tables/{table_id}/cells",
    response_model=list[SerializedCell],
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def find_cells(
    document_id: str,
    table_id: str,
    first_column: Optional[int] = Query(default=None, alias="firstColumn"),
    last_column: Optional[int] = Query(default=None, alias="lastColumn"),
    first_row: Optional[int] = Query(default=None, alias="firstRow"),
    last_row: Optional[int] = Query(default=None, alias="lastRow"),
    cell_service: CellService = Depends(Provide[Containers.cell_service]),
):
    column_span = (first_column, last_column) if first_column is not None and last_column is not None else None
    row_span = (first_row, last_row) if first_row is not None and last_row is not None else None
    return [
        SerializedCell.from_model(cell)
        for cell in cell_service.find_cells(
            document_id=str(document_id),
            table_id=table_id,
            column_span=column_span,
            row_span=row_span,
        )
    ]
