from uuid import uuid4

from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.additional_transport_expenses.repo import AdditionalTransportExpensesAbstractRepo
from src.tariffication.domain.additional_transport_expenses.repo_dto import (
    CreateAdditionalTransportExpenseRepoInput,
)
from src.tariffication.domain.additional_transport_expenses.services.create.argument import (
    CreateAdditionalTransportExpenseArgument,
)
from src.tariffication.domain.additional_transport_expenses.services.create.domain_event import (
    AdditionalTransportExpenseCreatedDomainEvent,
)
from src.tariffication.domain.additional_transport_expenses.services.create.result import (
    AdditionalTransportExpenseDomainResultDTO,
    CreateAdditionalTransportExpenseDomainResult,
)
from src.tariffication.domain.additional_transport_expenses.services.rules import (
    AdditionalTransportExpenseNotExist,
    NomenclatureExists,
    ParentExists,
)


class CreateAdditionalTransportExpenseDomainService(AbstractDomainService[AdditionalTransportExpensesAbstractRepo]):
    """Создание Доп расхода по транспорту"""

    async def execute(
        self,
        argument: CreateAdditionalTransportExpenseArgument,
    ) -> CreateAdditionalTransportExpenseDomainResult:

        await self.check_rule(AdditionalTransportExpenseNotExist(argument=argument, repo=self.repo))
        if argument.parent_id:
            await self.check_rule(ParentExists(id_=argument.parent_id, repo=self.repo))
        if argument.nomenclature_id:
            await self.check_rule(NomenclatureExists(id_=argument.nomenclature_id, repo=self.repo))

        repo_input = CreateAdditionalTransportExpenseRepoInput(
            name=argument.name,
            parent_id=argument.parent_id,
            nomenclature_id=argument.nomenclature_id,
            is_delivery_rate=argument.is_delivery_rate,
            vehicle_type=argument.vehicle_type,
            is_external=argument.is_external,
            is_archived=argument.is_archived or False,
            guid=argument.guid or uuid4(),
        )
        repo_output = await self.repo.create(input=repo_input)
        domain_event = AdditionalTransportExpenseCreatedDomainEvent(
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

        return CreateAdditionalTransportExpenseDomainResult(
            data=AdditionalTransportExpenseDomainResultDTO(id=repo_output.id),
            events=[domain_event],
            message=f'Создан Доп расход по транспорту id={repo_output.id}',
        )
