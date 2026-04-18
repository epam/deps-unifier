from pathlib import Path
from typing import Optional

from deps_unifier.domain.exceptions import NoFilePathProvided, TooManyFilePathsProvided

__all__ = ["UnificationFiles"]


class UnificationFiles:
    FIRST_ELEMENT_INDEX = 0
    MAX_CONTAINER_FILE_PATHS_NUMBER = 1

    def __init__(self, file_paths: list[str], container_document_extensions: Optional[set[str]] = None):
        self._file_paths = file_paths
        self._container_document_extensions = container_document_extensions or set()

        self._check_file_paths()

    @property
    def first_file_path(self) -> str:
        return self._file_paths[self.FIRST_ELEMENT_INDEX]

    @property
    def is_container(self) -> bool:
        return self._get_file_extension(self.first_file_path) in self._container_document_extensions

    def _check_file_paths(self) -> None:
        if not self._file_paths:
            raise NoFilePathProvided("No file path is provided for unification.")

        if self.is_container and len(self._file_paths) > self.MAX_CONTAINER_FILE_PATHS_NUMBER:
            raise TooManyFilePathsProvided("Only one container file can be provided for unification at a time.")

    @staticmethod
    def _get_file_extension(file_path: str) -> str:
        return Path(file_path).suffix.strip(".").lower()
