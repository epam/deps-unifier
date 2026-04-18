import logging
from http import HTTPStatus
from typing import Any, Dict, Optional

from dependency_injector.wiring import Provide, inject
from fastapi import Request

from deps_unifier.domain.exceptions import AuthError
from deps_unifier.extras.auth.deps_auth import DepsAuthService
from deps_unifier.extras.auth.exceptions import (
    DepsAuthError,
    EmptyAuthorizationHeader,
    InvalidAuthorizationHeaderFormat,
    InvalidJWTError,
)
from deps_unifier.infrastructure.access_management.context_vars import user

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PUBLIC_ENDPOINTS = (
    "/api/unifier/v1/docs",
    "/api/unifier/v1/openapi.json",
    "/api/unifier/v1/debug/500",
    "/api/unifier/v1/healthcheck",
    "/api/unifier/v1/service-info/version",
    "/favicon.ico",
)


@inject
def set_user_from_token(
    request: Request,
    auth_service: DepsAuthService = Provide["deps_auth_service"],
) -> None:
    if request.url.path in PUBLIC_ENDPOINTS:
        return

    try:
        user_credentials = auth_service.authorize(request.headers)
        _validate_user_organisation(user_credentials)
        user.set(user_credentials)
    except (EmptyAuthorizationHeader, InvalidAuthorizationHeaderFormat) as e:
        raise AuthError(
            detail=str(e),
            status_code=HTTPStatus.UNAUTHORIZED,
        )
    except InvalidJWTError:
        raise AuthError(
            detail="Invalid JWT",
            status_code=HTTPStatus.UNAUTHORIZED,
        )
    except DepsAuthError as e:
        raise AuthError(
            detail=str(e),
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
        )


def _validate_user_organisation(decoded_token: Dict[str, Any]) -> None:
    if not decoded_token.get("organisation"):
        raise AuthError(
            detail="User without organisation.",
            status_code=HTTPStatus.FORBIDDEN,
        )


def get_current_user_organisation() -> str:
    current_user = user.get(None)

    return get_user_organisation(current_user)


@inject
def get_user_organisation(
    user_object: Optional[Dict[str, Any]],
) -> str:
    if user_object is None:
        raise AuthError(
            detail="User is not set",
            status_code=HTTPStatus.FORBIDDEN,
        )

    return user_object["organisation"]
