from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends

from deps_unifier.api.endpoint_marker import MarkerRoute
from deps_unifier.api.endpoint_visibility import Visibility
from deps_unifier.api.serializers.build_info import SerializedBuildInfo
from deps_unifier.containers import Core

service_info_router = APIRouter(prefix="/service-info", route_class=MarkerRoute)


@service_info_router.get(
    "/version",
    tags=["Service Info"],
    response_model=SerializedBuildInfo,
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def get_build_info(build_info=Depends(Provide[Core.build_info])):
    return SerializedBuildInfo(**build_info)
