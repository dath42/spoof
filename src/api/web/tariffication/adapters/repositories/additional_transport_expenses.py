from sqlalchemy import select

from src.api.web.tariffication.application.repo_dto.additional_transport_expenses import (
    AdditionalTransportExpensesParentRepoDTO,
    GetAdditionalTransportExpensesParentsRepoOutput,
)
from src.api.web.tariffication.application.repositories.additional_transport_expenses import (
    AdditionalTransportExpensesForReadAbstractRepo,
)
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.tariffication.adapters.db.models.extra_services_rates import AdditionalTransportExpenseParent


class AdditionalTransportExpensesForReadAlchemyRepo(AdditionalTransportExpensesForReadAbstractRepo, AlchemyBaseRepo):
    async def get_additional_transport_expenses_parents(self) -> GetAdditionalTransportExpensesParentsRepoOutput:
        async with self.session_manager.use_session() as session:
            repo_parent_rows = (
                await session.execute(
                    select(
                        AdditionalTransportExpenseParent.id,
                        AdditionalTransportExpenseParent.name,
                        AdditionalTransportExpenseParent.parent_id,
                    ).order_by(
                        AdditionalTransportExpenseParent.nested_depth.asc(),
                    )
                )
            ).all()

        all_parents = {}
        top_level_parents = []
        for repo_parent_row in repo_parent_rows:
            parent = AdditionalTransportExpensesParentRepoDTO(
                id=repo_parent_row.id,
                name=repo_parent_row.name,
                children=[],
            )
            all_parents[repo_parent_row.id] = parent

            if repo_parent_row.parent_id:
                all_parents[repo_parent_row.parent_id].children.append(parent)
            else:
                top_level_parents.append(parent)

        return GetAdditionalTransportExpensesParentsRepoOutput(parents=tuple(top_level_parents))


class AdditionalTransportExpensesForReadInMemoryRepo(AdditionalTransportExpensesForReadAbstractRepo):
    def __init__(self):
        super().__init__()
        self.additional_transport_expenses_parents: list[AdditionalTransportExpensesParentRepoDTO] = []

    async def get_additional_transport_expenses_parents(self) -> GetAdditionalTransportExpensesParentsRepoOutput:
        return GetAdditionalTransportExpensesParentsRepoOutput(
            parents=tuple(self.additional_transport_expenses_parents),
        )
