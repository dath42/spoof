from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.additional_transport_expenses.repo import AdditionalTransportExpensesAbstractRepo
from src.tariffication.domain.additional_transport_expenses.repo_dto import (
    ParentFlatChildUpdateRepoDTO,
    UpdateAdditionalTransportExpenseParentRepoInput,
)
from src.tariffication.domain.additional_transport_expenses.services.rules import (
    ParentNestedDepthNotExceeded,
    ParentsAllChildrenNestedDepthNotExceeded,
    ParentsParentNotEqualParent,
    ParentsParentNotInParentsChildren,
)
from src.tariffication.domain.additional_transport_expenses.services.update_parent.argument import (
    UpdateAdditionalTransportExpenseParentArgument,
)
from src.tariffication.domain.additional_transport_expenses.services.update_parent.domain_event import (
    AdditionalTransportExpenseParentUpdatedDomainEvent,
)
from src.tariffication.domain.additional_transport_expenses.services.update_parent.result import (
    UpdateAdditionalTransportExpenseParentDomainResult,
)


class UpdateAdditionalTransportExpenseParentDomainService(
    AbstractDomainService[AdditionalTransportExpensesAbstractRepo],
):
    """Обновление папки для Доп расходов по транспорту"""

    async def execute(
        self,
        argument: UpdateAdditionalTransportExpenseParentArgument,
    ) -> UpdateAdditionalTransportExpenseParentDomainResult:
        if argument.parent_id:
            if argument.parent_id < argument.id:
                parent_new_parent = await self.repo.get_parent_by_id(argument.parent_id, with_children_lock=False)
                parent = await self.repo.get_parent_by_id(argument.id, with_children_lock=True)
            else:
                parent = await self.repo.get_parent_by_id(argument.id, with_children_lock=True)
                parent_new_parent = await self.repo.get_parent_by_id(argument.parent_id, with_children_lock=False)

            parent_new_nested_depth = parent_new_parent.nested_depth + 1
            await self.check_rules(
                [
                    ParentsParentNotEqualParent(parent_id=parent.id, parent_parent_id=parent_new_parent.id),
                    ParentsParentNotInParentsChildren(
                        parent_parent_id=parent_new_parent.id,
                        children_ids=tuple(child.id for child in parent.flat_children),
                    ),
                    ParentNestedDepthNotExceeded(
                        parent_nested_depth=parent_new_nested_depth,
                        max_nested_depth=argument.max_nested_depth,
                    ),
                ]
            )
        else:
            parent = await self.repo.get_parent_by_id(argument.id, with_children_lock=True)
            parent_new_nested_depth = 0

        if parent_new_nested_depth != parent.nested_depth:
            children_updates = tuple(
                ParentFlatChildUpdateRepoDTO(
                    id=child.id,
                    nested_depth=parent_new_nested_depth + (child.nested_depth - parent.nested_depth),
                )
                for child in parent.flat_children
            )
            await self.check_rule(
                ParentsAllChildrenNestedDepthNotExceeded(
                    children=children_updates,
                    max_nested_depth=argument.max_nested_depth,
                ),
            )
        else:
            children_updates = tuple()

        repo_input = UpdateAdditionalTransportExpenseParentRepoInput(
            id=argument.id,
            name=argument.name,
            nested_depth=parent_new_nested_depth,
            parent_id=argument.parent_id,
            flat_children_updates=children_updates,
        )
        repo_output = await self.repo.update_parent(input=repo_input)
        domain_event = AdditionalTransportExpenseParentUpdatedDomainEvent(
            id=repo_output.id,
            name=repo_output.name,
            guid=repo_output.guid,
            parent_id=repo_output.parent_id,
            nested_depth=repo_output.nested_depth,
            created_at=repo_output.created_at,
            updated_at=repo_output.updated_at,
        )

        return UpdateAdditionalTransportExpenseParentDomainResult(
            data=None,
            events=[domain_event],
            message=f'Обновлена папка для Доп расходов по транспорту id={repo_output.id}',
        )
