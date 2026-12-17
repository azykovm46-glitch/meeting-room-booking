class AuthenticationError(Exception):
    pass


class ForbiddenError(Exception):
    pass


class NotFoundError(Exception):
    pass


class ConflictError(Exception):
    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(message)


class BookingValidationError(Exception):
    def __init__(
        self,
        field: str,
        message: str,
        code: str = "VALIDATION_ERROR"
    ):
        self.field = field
        self.code = code
        super().__init__(message)

class InvalidRequestError(Exception):
    pass