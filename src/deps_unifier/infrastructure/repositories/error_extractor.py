import logging

from sqlalchemy.exc import StatementError

from deps_unifier.extras.datasource import Database
from deps_unifier.extras.datasource.constants import DBDriver
from deps_unifier.infrastructure.repositories.constants import (
    DatabaseErrorTypeEnum,
    PostgresErrorCodeEnum,
)

logger = logging.getLogger(__name__)


def extract_database_error_type(err: StatementError, database: Database) -> DatabaseErrorTypeEnum:
    if database.engine.driver == DBDriver.PG8000:
        return convert_pgcode_to_error_type(err.orig.args[0]["C"])
    if database.engine.driver == DBDriver.PSYCOPG2:
        return convert_pgcode_to_error_type(err.orig.pgcode)

    msg = f"Unsupported database driver '{database.engine.driver}' during extracting error type"
    logger.error(msg)
    raise  # noqa: WPS467


def convert_pgcode_to_error_type(code: str) -> DatabaseErrorTypeEnum:
    code2error_type = {
        PostgresErrorCodeEnum.UNIQUE_VIOLATION.value: DatabaseErrorTypeEnum.UNIQUE_VIOLATION,
        PostgresErrorCodeEnum.FOREIGN_KEY_VIOLATION.value: DatabaseErrorTypeEnum.FOREIGN_KEY_VIOLATION,
    }

    if code not in code2error_type:
        raise  # noqa: WPS467

    return code2error_type[code]
