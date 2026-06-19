from uuid import uuid4

from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.additional_transport_expenses.repo import AdditionalTransportExpensesAbstractRepo
from src.tariffication.domain.additional_transport_expenses.repo_dto import (
    CreateAdditionalTransportExpenseParentRepoInput,
)
from src.tariffication.domain.additional_transport_expenses.services.create_parent.argument import (
    CreateAdditionalTransportExpenseParentArgument,
)
from src.tariffication.domain.additional_transport_expenses.services.create_parent.domain_event import (
    AdditionalTransportExpenseParentCreatedDomainEvent,
)
from src.tariffication.domain.additional_transport_expenses.services.create_parent.result import (
    AdditionalTransportExpenseParentDomainResultDTO,
    CreateAdditionalTransportExpenseParentDomainResult,
)
from src.tariffication.domain.additional_transport_expenses.services.rules import ParentNestedDepthNotExceeded


class CreateAdditionalTransportExpenseParentDomainService(
    AbstractDomainService[AdditionalTransportExpensesAbstractRepo],
):
    """Создание папки для Доп расходов по транспорту"""

    async def execute(
        self,
        argument: CreateAdditionalTransportExpenseParentArgument,
    ) -> CreateAdditionalTransportExpenseParentDomainResult:

        if argument.parent_id:
            new_parent_parent = await self.repo.get_parent_by_id(argument.parent_id, with_children_lock=False)
            new_parent_nested_depth = new_parent_parent.nested_depth + 1
            await self.check_rule(
                ParentNestedDepthNotExceeded(
                    parent_nested_depth=new_parent_nested_depth,
                    max_nested_depth=argument.max_nested_depth,
                ),
            )
        else:
            new_parent_nested_depth = 0

        repo_input = CreateAdditionalTransportExpenseParentRepoInput(
            name=argument.name,
            guid=argument.guid or uuid4(),
            nested_depth=new_parent_nested_depth,
            parent_id=argument.parent_id,
        )
        repo_output = await self.repo.create_parent(input=repo_input)
        domain_event = AdditionalTransportExpenseParentCreatedDomainEvent(
            id=repo_output.id,
            name=repo_output.name,
            guid=repo_output.guid,
            parent_id=repo_output.parent_id,
            nested_depth=repo_output.nested_depth,
            created_at=repo_output.created_at,
            updated_at=repo_output.updated_at,
        )

        return CreateAdditionalTransportExpenseParentDomainResult(
            data=AdditionalTransportExpenseParentDomainResultDTO(id=repo_output.id),
            events=[domain_event],
            message=f'Создана папка для Доп расходов по транспорту id={repo_output.id}',
        )
