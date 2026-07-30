from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities.loan import Loan
from app.domain.enums import LoanStatus
from app.repositories.interfaces.loan_repository import LoanRepository
from app.repositories.sqlalchemy.mappers import loan_to_domain, loan_to_model
from app.repositories.sqlalchemy.models import LoanModel


class SqlAlchemyLoanRepository(LoanRepository):
    def __init__(self, db: Session):
        self.db = db

    def add(self, loan: Loan) -> Loan:
        model = loan_to_model(loan)
        self.db.add(model)
        self.db.flush()
        return loan_to_domain(model)

    def get_by_id(self, loan_id: int) -> Optional[Loan]:
        model = self.db.get(LoanModel, loan_id)
        return loan_to_domain(model) if model else None

    def list_active_for_member(self, member_id: int) -> List[Loan]:
        models = self.db.scalars(
            select(LoanModel).where(
                LoanModel.member_id == member_id,
                LoanModel.status.in_([LoanStatus.ACTIVE.value, LoanStatus.OVERDUE.value]),
            )
        ).all()
        return [loan_to_domain(m) for m in models]

    def list_for_member(self, member_id: int) -> List[Loan]:
        models = self.db.scalars(select(LoanModel).where(LoanModel.member_id == member_id)).all()
        return [loan_to_domain(m) for m in models]

    def list_all(self) -> List[Loan]:
        models = self.db.scalars(select(LoanModel)).all()
        return [loan_to_domain(m) for m in models]

    def update(self, loan: Loan) -> Loan:
        model = self.db.get(LoanModel, loan.id)
        loan_to_model(loan, model)
        self.db.flush()
        return loan_to_domain(model)
