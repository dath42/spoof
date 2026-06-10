import datetime as dt

import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_delivery_rates.action import GetDeliveryRatesAction
from src.api.web.tariffication.application.actions.get_delivery_rates.query import GetDeliveryRatesQuery
from src.api.web.tariffication.application.actions.get_delivery_rates.sorting_enum import DeliveryRateSortingEnum
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.domain.enums import StatusesEnum, TransportationTypesEnum


DEFAULT_PAGINATION = PageSizePagination(page=1, size=100)


class TestGetDeliveryRatesAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadInMemoryRepo()
        self.action = GetDeliveryRatesAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_read__proper_call_no_delivery_rates__return_empty(self):
        # act
        action_result = await self.action.read(query=GetDeliveryRatesQuery(pagination=DEFAULT_PAGINATION))

        # assert
        assert not action_result.delivery_rates
        assert action_result.total_count == 0

    @pytest.mark.asyncio
    async def test_read__proper_call_delivery_rates_exist__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        delivery_rate = create_delivery_rate_repo_output_dto(loading_places='Москва')
        other_rate = create_delivery_rate_repo_output_dto(
            transportation_type=TransportationTypesEnum.RAILWAY,
            loading_places='Казань',
        )
        self.repo.delivery_rates.extend([delivery_rate, other_rate])

        # act
        action_result = await self.action.read(
            query=GetDeliveryRatesQuery(
                pagination=DEFAULT_PAGINATION,
                transportation_type=TransportationTypesEnum.AUTO,
            ),
        )

        # assert
        assert len(action_result.delivery_rates) == 1
        assert action_result.total_count == 1
        assert action_result.delivery_rates[0].id == delivery_rate.id
        assert action_result.delivery_rates[0].loading_places == 'Москва'

    @pytest.mark.asyncio
    async def test_read__search_by_comment__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        matched = create_delivery_rate_repo_output_dto(comment='особый тариф')
        self.repo.delivery_rates.extend(
            [
                matched,
                create_delivery_rate_repo_output_dto(comment='другой тариф'),
            ],
        )

        # act
        action_result = await self.action.read(
            query=GetDeliveryRatesQuery(pagination=DEFAULT_PAGINATION, search_str='особ'),
        )

        # assert
        assert action_result.total_count == 1
        assert action_result.delivery_rates[0].id == matched.id

    @pytest.mark.asyncio
    async def test_read__filter_by_status__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        active = create_delivery_rate_repo_output_dto(status=StatusesEnum.ACTIVE)
        draft = create_delivery_rate_repo_output_dto(status=StatusesEnum.DRAFT)
        self.repo.delivery_rates.extend([active, draft])

        # act
        action_result = await self.action.read(
            query=GetDeliveryRatesQuery(pagination=DEFAULT_PAGINATION, status=StatusesEnum.ACTIVE),
        )

        # assert
        assert action_result.total_count == 1
        assert action_result.delivery_rates[0].id == active.id

    @pytest.mark.asyncio
    async def test_read__filter_by_date__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        filter_date = dt.date(2026, 6, 1)
        matched = create_delivery_rate_repo_output_dto(
            period_start_at=dt.datetime(2026, 5, 1, tzinfo=dt.UTC),
            period_end_at=dt.datetime(2026, 7, 1, tzinfo=dt.UTC),
        )
        expired = create_delivery_rate_repo_output_dto(
            period_start_at=dt.datetime(2026, 1, 1, tzinfo=dt.UTC),
            period_end_at=dt.datetime(2026, 2, 1, tzinfo=dt.UTC),
        )
        self.repo.delivery_rates.extend([matched, expired])

        # act
        action_result = await self.action.read(
            query=GetDeliveryRatesQuery(pagination=DEFAULT_PAGINATION, date=filter_date),
        )

        # assert
        assert action_result.total_count == 1
        assert action_result.delivery_rates[0].id == matched.id

    @pytest.mark.asyncio
    async def test_read__filter_by_currency__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        matched = create_delivery_rate_repo_output_dto(currency=CurrencyEnum.RUB)
        self.repo.delivery_rates.extend(
            [
                matched,
                create_delivery_rate_repo_output_dto(currency=CurrencyEnum.USD),
            ],
        )

        # act
        action_result = await self.action.read(
            query=GetDeliveryRatesQuery(pagination=DEFAULT_PAGINATION, currency=CurrencyEnum.RUB),
        )

        # assert
        assert action_result.total_count == 1
        assert action_result.delivery_rates[0].id == matched.id

    @pytest.mark.asyncio
    async def test_read__filter_by_loading_region__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        matched = create_delivery_rate_repo_output_dto(loading_region_ids=(10,))
        self.repo.delivery_rates.extend(
            [
                matched,
                create_delivery_rate_repo_output_dto(loading_region_ids=(20,)),
            ],
        )

        # act
        action_result = await self.action.read(
            query=GetDeliveryRatesQuery(pagination=DEFAULT_PAGINATION, loading_region_id=10),
        )

        # assert
        assert action_result.total_count == 1
        assert action_result.delivery_rates[0].id == matched.id

    @pytest.mark.asyncio
    async def test_read__pagination_second_page__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        self.repo.delivery_rates.extend(
            [
                create_delivery_rate_repo_output_dto(id=1, loading_places='А'),
                create_delivery_rate_repo_output_dto(id=2, loading_places='Б'),
                create_delivery_rate_repo_output_dto(id=3, loading_places='В'),
            ],
        )

        # act
        action_result = await self.action.read(
            query=GetDeliveryRatesQuery(pagination=PageSizePagination(page=2, size=2)),
        )

        # assert
        assert action_result.total_count == 3
        assert len(action_result.delivery_rates) == 1
        assert action_result.delivery_rates[0].loading_places == 'В'

    @pytest.mark.asyncio
    async def test_read__sort_by_loading_places_desc__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        self.repo.delivery_rates.extend(
            [
                create_delivery_rate_repo_output_dto(loading_places='А'),
                create_delivery_rate_repo_output_dto(loading_places='Я'),
            ],
        )

        # act
        action_result = await self.action.read(
            query=GetDeliveryRatesQuery(
                pagination=DEFAULT_PAGINATION,
                sort_fields=[DeliveryRateSortingEnum.LOADING_PLACES_DESC],
            ),
        )

        # assert
        assert action_result.total_count == 2
        assert action_result.delivery_rates[0].loading_places == 'Я'
        assert action_result.delivery_rates[1].loading_places == 'А'
