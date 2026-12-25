class ApiError(Exception):
    """Base class for todo-api errors"""


class NotFoundError(ApiError):
    """Resource not found"""


class InvalidDataError(ApiError):
    """Incorrect or empty data"""