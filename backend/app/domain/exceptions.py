class DomainError(Exception):
    """Base class for all domain rule violations."""


class InvalidISBNError(DomainError):
    pass


class InvalidEmailError(DomainError):
    pass


class MemberSuspendedError(DomainError):
    pass


class LoanLimitExceededError(DomainError):
    pass


class OverdueLoansExistError(DomainError):
    pass


class BookCopyUnavailableError(DomainError):
    pass


class BookFullyAvailableError(DomainError):
    """Raised when a member tries to reserve a book that already has an available copy."""


class LoanAlreadyReturnedError(DomainError):
    pass


class DuplicateReservationError(DomainError):
    pass
