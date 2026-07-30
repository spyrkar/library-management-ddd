from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities.loan import Loan


class LoanRepository(ABC):
    @abstractmethod
    def add(self, loan: Loan) -> Loan: ...

    @abstractmethod
    def get_by_id(self, loan_id: int) -> Optional[Loan]: ...

    @abstractmethod
    def list_active_for_member(self, member_id: int) -> List[Loan]: ...

    @abstractmethod
    def list_for_member(self, member_id: int) -> List[Loan]: ...

    @abstractmethod
    def list_all(self) -> List[Loan]: ...

    @abstractmethod
    def update(self, loan: Loan) -> Loan: ...
