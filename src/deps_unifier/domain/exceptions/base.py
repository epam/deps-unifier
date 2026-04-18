__all__ = [
    "UnifierException",
    "BusinessException",
    "NotFoundError",
    "IllegalArgument",
    "DocumentTypeExists",
    "ForbiddenError",
    "UnifiedDataNotFound",
    "UnifiedImageNotFound",
    "NoFilePathProvided",
    "TooManyFilePathsProvided",
]


class UnifierException(Exception):
    code = "unifier_exception"


class BusinessException(UnifierException):
    code = "business_exception"


class NotFoundError(BusinessException):
    code = "not_found_error"


class IllegalArgument(UnifierException):
    code = "illegal_argument"


class DocumentTypeExists(BusinessException):
    code = "document_type_exists"


class ForbiddenError(UnifierException):
    code = "forbidden_error"


class UnifiedDataNotFound(NotFoundError):
    code = "unified_data_not_found_error"


class UnifiedImageNotFound(NotFoundError):
    code = "unified_image_not_found"


class NoFilePathProvided(BusinessException):
    code = "no_file_path_provided"


class TooManyFilePathsProvided(BusinessException):
    code = "to_many_file_paths_provided"
