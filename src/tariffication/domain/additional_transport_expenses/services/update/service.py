from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.additional_transport_expenses.repo import AdditionalTransportExpensesAbstractRepo
from src.tariffication.domain.additional_transport_expenses.repo_dto import UpdateAdditionalTransportExpenseRepoInput
from src.tariffication.domain.additional_transport_expenses.services.rules import (
    AdditionalTransportExpenseExists,
    AdditionalTransportExpenseNotExist,
    NomenclatureExists,
    ParentExists,
)
from src.tariffication.domain.additional_transport_expenses.services.update.argument import (
    UpdateAdditionalTransportExpenseArgument,
)
from src.tariffication.domain.additional_transport_expenses.services.update.domain_event import (
    AdditionalTransportExpenseUpdatedDomainEvent,
)
from src.tariffication.domain.additional_transport_expenses.services.update.result import (
    UpdateAdditionalTransportExpenseDomainResult,
)


class UpdateAdditionalTransportExpenseDomainService(AbstractDomainService[AdditionalTransportExpensesAbstractRepo]):
    """Обновление Доп расхода по транспорту"""

    async def execute(
        self,
        argument: UpdateAdditionalTransportExpenseArgument,
    ) -> UpdateAdditionalTransportExpenseDomainResult:
        rules = [
            AdditionalTransportExpenseExists(id_=argument.id, repo=self.repo),
            AdditionalTransportExpenseNotExist(argument=argument, repo=self.repo),
        ]
        if argument.parent_id:
            rules.append(ParentExists(id_=argument.parent_id, repo=self.repo))
        if argument.nomenclature_id:
            rules.append(NomenclatureExists(id_=argument.nomenclature_id, repo=self.repo))

        await self.check_rules(rules=rules)

        repo_input = UpdateAdditionalTransportExpenseRepoInput(
            id=argument.id,
            name=argument.name,
            parent_id=argument.parent_id,
            nomenclature_id=argument.nomenclature_id,
            is_delivery_rate=argument.is_delivery_rate,
            vehicle_type=argument.vehicle_type,
            is_archived=argument.is_archived,
        )
        repo_output = await self.repo.update(input=repo_input)
        domain_event = AdditionalTransportExpenseUpdatedDomainEvent(
            id=repo_output.id,
            created_at=repo_output.created_at,
            updated_at=repo_output.updated_at,
            name=repo_output.name,
            parent_id=repo_output.parent_id,
            nomenclature_id=repo_output.nomenclature_id,
            is_delivery_rate=repo_output.is_delivery_rate,
            is_external=repo_output.is_external,
            is_archived=repo_output.is_archived,
            guid=repo_output.guid,
            vehicle_type=repo_output.vehicle_type,
        )

        return UpdateAdditionalTransportExpenseDomainResult(
            data=None,
            events=[domain_event],
            message=f'Обновлен Доп расход по транспорту id={repo_output.id}',
        )
