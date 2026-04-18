from http import HTTPStatus

from dependency_injector.wiring import Provide, inject
from deps_unified_data.serializers import SerializedCell
from fastapi import APIRouter, Depends

from deps_unifier.api.endpoint_marker import MarkerRoute
from deps_unifier.api.endpoint_visibility import Visibility
from deps_unifier.application import CellService  # type: ignore
from deps_unifier.containers import Containers

cell_router = APIRouter(prefix="/cells", tags=["Cells"], route_class=MarkerRoute)


@cell_router.post(
    "",
    status_code=HTTPStatus.CREATED,
    description="Endpoint must be used only in extraction plugins. NOT for external use.",
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def save_cells(
    cells: list[SerializedCell],
    cell_service: CellService = Depends(Provide[Containers.cell_service]),
):
    cell_service.save_raw([cell.to_dict() for cell in cells])
