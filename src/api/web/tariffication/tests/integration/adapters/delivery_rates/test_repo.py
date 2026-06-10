import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadAlchemyRepo
from src.api.web.tariffication.application.actions.get_delivery_rates.sorting_enum import DeliveryRateSortingEnum
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.domain.enums import TransportationTypesEnum


class TestTarifficationForReadAlchemyRepoDeliveryRates:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadAlchemyRepo(
            session_manager=AsyncAlchemySessionManager(),
        )

    @pytest.mark.asyncio
    async def test_get_delivery_rates__proper_call_no_delivery_rates__return_empty(
        self,
        db_session_in_active_transaction,
        get_delivery_rates_repo_input,
        assert_num_queries,
    ):
        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_delivery_rates(repo_input=get_delivery_rates_repo_input())

        # assert
        assert not repo_result.delivery_rates
        assert repo_result.total_count == 0

    @pytest.mark.asyncio
    async def test_get_delivery_rates__proper_call_delivery_rates_exist__return_expected(
        self,
        create_delivery_rate,
        db_session_in_active_transaction,
        get_delivery_rates_repo_input,
        assert_num_queries,
    ):
        # arrange
        delivery_rate = await create_delivery_rate(loading_places_view='Москва')
        await create_delivery_rate(
            transportation_type=TransportationTypesEnum.RAILWAY,
            loading_places_view='Казань',
        )

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_delivery_rates(
                repo_input=get_delivery_rates_repo_input(transportation_type=TransportationTypesEnum.AUTO),
            )

        # assert
        assert len(repo_result.delivery_rates) == 1
        assert repo_result.total_count == 1
        result_rate = repo_result.delivery_rates[0]
        assert result_rate.id == delivery_rate.id
        assert result_rate.loading_places == 'Москва'
        assert result_rate.responsible_person.full_name == 'Иванов Иван'
        assert result_rate.responsible_person.division == 'Склад Техно'

    @pytest.mark.asyncio
    async def test_get_delivery_rates__search_by_comment__return_expected(
        self,
        create_delivery_rate,
        db_session_in_active_transaction,
        get_delivery_rates_repo_input,
        assert_num_queries,
    ):
        # arrange
        matched = await create_delivery_rate(comment='особый тариф')
        await create_delivery_rate(comment='другой тариф')

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_delivery_rates(
                repo_input=get_delivery_rates_repo_input(search_str='особ'),
            )

        # assert
        assert len(repo_result.delivery_rates) == 1
        assert repo_result.total_count == 1
        assert repo_result.delivery_rates[0].id == matched.id

    @pytest.mark.asyncio
    async def test_get_delivery_rates__filter_by_loading_region__return_expected(
        self,
        create_delivery_rate,
        create_region,
        db_session_in_active_transaction,
        get_delivery_rates_repo_input,
        assert_num_queries,
    ):
        # arrange
        region = await create_region()
        matched = await create_delivery_rate(loading_region=region)
        await create_delivery_rate()

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_delivery_rates(
                repo_input=get_delivery_rates_repo_input(loading_region_id=region.id),
            )

        # assert
        assert len(repo_result.delivery_rates) == 1
        assert repo_result.total_count == 1
        assert repo_result.delivery_rates[0].id == matched.id

    @pytest.mark.asyncio
    async def test_get_delivery_rates__filter_by_currency__return_expected(
        self,
        create_delivery_rate,
        db_session_in_active_transaction,
        get_delivery_rates_repo_input,
        assert_num_queries,
    ):
        # arrange
        matched = await create_delivery_rate(currency=CurrencyEnum.RUB)
        await create_delivery_rate(currency=CurrencyEnum.USD)

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_delivery_rates(
                repo_input=get_delivery_rates_repo_input(currency=CurrencyEnum.RUB),
            )

        # assert
        assert len(repo_result.delivery_rates) == 1
        assert repo_result.total_count == 1
        assert repo_result.delivery_rates[0].id == matched.id

    @pytest.mark.asyncio
    async def test_get_delivery_rates__pagination__return_expected(
        self,
        create_delivery_rate,
        db_session_in_active_transaction,
        get_delivery_rates_repo_input,
        assert_num_queries,
    ):
        # arrange
        await create_delivery_rate(loading_places_view='А')
        await create_delivery_rate(loading_places_view='Б')
        await create_delivery_rate(loading_places_view='В')

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_delivery_rates(
                repo_input=get_delivery_rates_repo_input(page=2, size=2),
            )

        # assert
        assert repo_result.total_count == 3
        assert len(repo_result.delivery_rates) == 1

    @pytest.mark.asyncio
    async def test_get_delivery_rates__sort_by_loading_places_desc__return_expected(
        self,
        create_delivery_rate,
        db_session_in_active_transaction,
        get_delivery_rates_repo_input,
        assert_num_queries,
    ):
        # arrange
        await create_delivery_rate(loading_places_view='А')
        await create_delivery_rate(loading_places_view='Я')

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_delivery_rates(
                repo_input=get_delivery_rates_repo_input(
                    sort_fields=[DeliveryRateSortingEnum.LOADING_PLACES_DESC],
                ),
            )

        # assert
        assert repo_result.total_count == 2
        assert repo_result.delivery_rates[0].loading_places == 'Я'
        assert repo_result.delivery_rates[1].loading_places == 'А'
