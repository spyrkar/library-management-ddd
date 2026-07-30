class ApplicationError(Exception):
    """Base class for application/service-layer errors (as opposed to domain rule violations)."""


class NotFoundError(ApplicationError):
    pass


class InvalidCredentialsError(ApplicationError):
    pass


class EmailAlreadyRegisteredError(ApplicationError):
    pass


class NoAvailableCopyError(ApplicationError):
    pass
