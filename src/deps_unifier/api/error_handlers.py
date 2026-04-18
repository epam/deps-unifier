import logging
from http import HTTPStatus

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette import status
from starlette.requests import Request

from deps_unifier.api.serializers.error import SerializedError
from deps_unifier.domain.exceptions import (
    ForbiddenError,
    NotFoundError,
    UnifierException,
)

logger = logging.getLogger(__name__)


def json_unifier_error_handler(error: UnifierException, status_code: int):
    error_message = SerializedError(code=error.code, message=str(error)).model_dump()
    return JSONResponse(status_code=status_code, content=error_message)


def register_error_handler(app: FastAPI) -> None:
    @app.exception_handler(UnifierException)
    def handle_unifier_exception(req: Request, error: UnifierException):  # noqa: WPS430
        mapper = [
            (NotFoundError, HTTPStatus.NOT_FOUND),
            (UnifierException, HTTPStatus.BAD_REQUEST),
            (ForbiddenError, HTTPStatus.FORBIDDEN),
        ]

        for error_type, status_code in mapper:
            if issubclass(type(error), error_type):
                return json_unifier_error_handler(error, status_code)

    @app.exception_handler(ValidationError)
    def bad_request(req: Request, exc: ValidationError):  # noqa: WPS430
        return JSONResponse(
            status_code=HTTPStatus.BAD_REQUEST,
            content=SerializedError(code="bad_request", message=str(exc)).model_dump(),
        )

    @app.exception_handler(Exception)
    def handle_all_errors(req: Request, error: Exception):  # noqa: WPS430
        logger.error(f"Unhandled error {error}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=SerializedError(code="unhandled_error", message=str(error)).model_dump(),
        )
