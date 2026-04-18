import logging
import os
from typing import Awaitable, Callable

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import Response

from deps_unifier import api, constants, messaging
from deps_unifier.api.error_handlers import (
    json_unifier_error_handler,
    register_error_handler,
)
from deps_unifier.containers import Containers
from deps_unifier.domain.exceptions import AuthError
from deps_unifier.extras.fastapi_utils import add_auth_to_openapi
from deps_unifier.infrastructure.access_management.context_vars import user
from deps_unifier.settings import Settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_containers() -> Containers:
    settings = Settings()
    containers = Containers(messaging_driver_settings=settings.messaging_driver_settings)
    containers.config.from_dict(settings.model_dump())
    containers.init_resources()
    containers.wire(
        packages=[api, messaging],
    )

    if containers.config.instrumentation_enabled():
        from deps_observability_instrumentation import (  # noqa: WPS433
            instrument_external_clients,
            instrument_messaging,
            setup_instrumentation,
        )

        setup_instrumentation()
        instrument_messaging(containers.messaging.producer(), containers.messaging.consumer())
        instrument_external_clients([containers.datasources.storage_client()])
        logger.info("Instrumentation enabled.")

    if containers.config.authentication.enabled():
        containers.message_brokers.broker_client().user_context = user

    containers.core.wire(
        modules=[api.endpoints.service_info],
    )
    containers.datasources.wire(
        modules=[api.endpoints.healthcheck],
    )

    return containers


def create_fastapi() -> FastAPI:  # noqa: WPS213
    containers: Containers = init_containers()

    fastapi_app = FastAPI(
        title=constants.PROJECT_NAME,
        version=containers.config.version(),
        docs_url=f"{constants.API_PREFIX}{constants.SWAGGER_DOC_URL}"
        if containers.config.documentation_enabled()
        else None,
        description=constants.DESCRIPTION,
        openapi_url=f"{constants.API_PREFIX}/openapi.json" if containers.config.documentation_enabled() else None,
    )
    fastapi_app.include_router(api.debug_router, prefix=constants.API_PREFIX)
    fastapi_app.include_router(api.healthcheck_router, prefix=constants.API_PREFIX)
    fastapi_app.include_router(api.service_info_router, prefix=constants.API_PREFIX)
    fastapi_app.include_router(api.unified_data_router, prefix=constants.API_PREFIX)
    fastapi_app.include_router(api.cell_router, prefix=constants.API_PREFIX)
    fastapi_app.containers = containers

    if containers.config.authentication.enabled():
        register_auth(fastapi_app)

    register_error_handler(fastapi_app)

    return fastapi_app


def register_auth(app: FastAPI):
    add_auth_to_openapi(app)

    @app.middleware("http")
    async def handle_authorization(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        try:
            api.auth.set_user_from_token(request)
        except AuthError as err:
            return json_unifier_error_handler(err, err.status_code)
        return await call_next(request)


def run_api():
    use_web_concurrency = "WEB_CONCURRENCY" in os.environ
    options = {
        "host": "0.0.0.0",  # noqa: S104
        "port": 8000,
        "log_level": "debug",
        "workers": os.getenv("WEB_CONCURRENCY") if use_web_concurrency else 3,
        "reload": os.getenv("ENV", "prod") == "development",
    }

    uvicorn.run("deps_unifier.entrypoint:create_fastapi", **options)


def run_message_dispatcher() -> None:
    containers: Containers = init_containers()

    containers.document_type_service().initialize()

    dispatcher = containers.message_dispatcher()
    dispatcher.start_consuming()
