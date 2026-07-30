from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from app.domain.enums import LoanStatus
from app.domain.exceptions import LoanAlreadyReturnedError

FINE_RATE_PER_DAY = 0.50


@dataclass
class Loan:
    """Aggregate root: a member borrowing a specific book copy for a bounded period."""

    member_id: int
    book_copy_id: int
    loan_date: datetime
    due_date: datetime
    return_date: Optional[datetime] = None
    status: LoanStatus = LoanStatus.ACTIVE
    id: Optional[int] = None

    def is_overdue(self, as_of: Optional[datetime] = None) -> bool:
        if self.status is LoanStatus.RETURNED:
            return False
        reference = as_of or datetime.utcnow()
        return reference > self.due_date

    def calculate_fine(self, as_of: Optional[datetime] = None) -> float:
        """Fine accrued so far: days overdue (relative to return date, or now if still out) * rate."""
        reference = self.return_date or as_of or datetime.utcnow()
        overdue_days = (reference - self.due_date).days
        if overdue_days <= 0:
            return 0.0
        return round(overdue_days * FINE_RATE_PER_DAY, 2)

    def mark_returned(self, return_date: Optional[datetime] = None) -> None:
        if self.status is LoanStatus.RETURNED:
            raise LoanAlreadyReturnedError(f"Loan {self.id} has already been returned")
        self.return_date = return_date or datetime.utcnow()
        self.status = LoanStatus.RETURNED

    def refresh_status(self, as_of: Optional[datetime] = None) -> None:
        """Recompute ACTIVE/OVERDUE based on the current time (does not affect RETURNED loans)."""
        if self.status is LoanStatus.RETURNED:
            return
        self.status = LoanStatus.OVERDUE if self.is_overdue(as_of) else LoanStatus.ACTIVE
