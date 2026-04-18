from enum import Enum

__all__ = ["DBDialect", "DBDriver"]


class DBDialect(str, Enum):
    POSTGRES = "postgresql"
    MSSQL = "mssql"


class DBDriver(str, Enum):
    PSYCOPG2 = "psycopg2"
    PG8000 = "pg8000"
    PYTDS = "pytds"
    PYODBC = "pyodbc"
