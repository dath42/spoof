import pytest

from src.api.web.tariffication.adapters.repositories.geographic_rules import GeographicRulesForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_geographic_rule.action import GetGeographicRuleAction
from src.api.web.tariffication.application.actions.get_geographic_rule.query import GetGeographicRuleQuery
from src.api.web.tariffication.application.actions.get_geographic_rule.result import GetGeographicRuleResult
from src.api.web.tariffication.application.repo_dto.geographic_rules import (
    GeographicRuleDeliveryPlaceRepoDTO,
    GeographicRuleParentRepoDTO,
    GeographicRuleRepoOutput,
)
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.domain.exceptions import NotFoundException


class TestGetGeographicRuleAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = GeographicRulesForReadInMemoryRepo()
        self.action = GetGeographicRuleAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_execute_query__proper_call__returned_expected(self):
        # arrange
        geographic_rule_id = 1
        self.repo.georgaphic_rule_dto_list.clear()
        existing_record = GeographicRuleRepoOutput(
            id=geographic_rule_id,
            name='name',
            priority=4,
            polygon=(('39.88728552138921', '43.48970585633234'), ('39.98238592422051', '43.492455392335785')),
            is_archived=False,
            delivery_place=GeographicRuleDeliveryPlaceRepoDTO(id=11, name='delivery_place'),
            parent=GeographicRuleParentRepoDTO(id=22, name='parent'),
        )
        self.repo.georgaphic_rule_dto_list.append(existing_record)
        query = GetGeographicRuleQuery(id=geographic_rule_id)

        # act
        action_result: GetGeographicRuleResult = await self.action.execute_query(query=query)

        # assert
        assert action_result.id == geographic_rule_id
        assert action_result.name == existing_record.name
        assert action_result.priority == existing_record.priority
        assert action_result.polygon == existing_record.polygon
        assert action_result.is_archived == existing_record.is_archived
        assert action_result.delivery_place.id == existing_record.delivery_place.id
        assert action_result.delivery_place.name == existing_record.delivery_place.name
        assert action_result.parent is not None
        assert existing_record.parent is not None
        assert action_result.parent.id == existing_record.parent.id
        assert action_result.parent.name == existing_record.parent.name

    @pytest.mark.asyncio
    async def test_execute_query__object_not_exists__raised_exception(self):
        # arrange
        self.repo.georgaphic_rule_dto_list.clear()
        geographic_rule_id = 1
        query = GetGeographicRuleQuery(id=geographic_rule_id)

        # act
        with pytest.raises(NotFoundException) as exc:
            await self.action.execute_query(query=query)

        # assert
        assert exc.value.code is None
        assert str(exc.value) == f'Географическое правило id: {geographic_rule_id} не найдено.'
