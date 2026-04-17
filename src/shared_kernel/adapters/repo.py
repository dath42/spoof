from src.shared_kernel.adapters.db.transaction import AsyncSQLAlchemyTransaction
from src.shared_kernel.application.abstract_repo import AbstractRepo


class SQLAlchemyBaseRepo(AbstractRepo):
    def __init__(self, transaction: AsyncSQLAlchemyTransaction):
        self.transaction = transaction
