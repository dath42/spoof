import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_delivery_rate.action import GetDeliveryRateAction
from src.api.web.tariffication.application.actions.get_delivery_rate.query import GetDeliveryRateQuery
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.domain.exceptions import NotFoundException


class TestGetDeliveryRateAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadInMemoryRepo()
        self.action = GetDeliveryRateAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_execute_query__proper_call__returned_expected(self, create_get_delivery_rate_repo_output_dto):
        # arrange
        delivery_rate_id = 1
        existing_record = create_get_delivery_rate_repo_output_dto(id=delivery_rate_id)
        self.repo.delivery_rate_details.append(existing_record)
        query = GetDeliveryRateQuery(id=delivery_rate_id)

        # act
        action_result = await self.action.execute_query(query=query)

        # assert
        assert action_result.id == delivery_rate_id
        assert len(action_result.loading_places) == 1
        assert action_result.loading_places[0].name == 'Москва'
        assert action_result.comment == existing_record.comment
        assert action_result.responsible_person.full_name == 'Иванов Иван'
        assert len(action_result.direction_costs) == 1
        assert action_result.direction_costs[0].region == 'Московская область'
        assert action_result.direction_costs[0].vehicle_types[0].name == '5т тент'

    @pytest.mark.asyncio
    async def test_execute_query__object_not_exists__raised_exception(self):
        # arrange
        delivery_rate_id = 1
        query = GetDeliveryRateQuery(id=delivery_rate_id)

        # act
        with pytest.raises(NotFoundException) as exc:
            await self.action.execute_query(query=query)

        # assert
        assert exc.value.code == 'DELIVERY_RATE_NOT_FOUND'
        assert str(exc.value) == f'Тариф доставки id: {delivery_rate_id} не найден.'
