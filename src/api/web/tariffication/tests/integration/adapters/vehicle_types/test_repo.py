import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadAlchemyRepo
from src.api.web.tariffication.application.actions.get_vehicle_types.query import GetVehicleTypesQuery
from src.api.web.tariffication.application.actions.get_vehicle_types.sorting_enum import VehicleTypeSortingEnum
from src.api.web.tariffication.common_enums import VehicleTypeEnum
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.domain.enums import BodyTypesEnum, VehicleTypesEnum


@pytest.mark.integration
class TestTarifficationForReadAlchemyRepoVehicleTypes:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadAlchemyRepo(
            session_manager=AsyncAlchemySessionManager(),
        )

    @pytest.mark.asyncio
    async def test_get_vehicle_types__proper_call_no_vehicle_types__return_empty(
        self,
        db_session,
        get_vehicle_types_repo_input,
    ):
        # act
        repo_result = await self.repo.get_vehicle_types(
            repo_input=get_vehicle_types_repo_input(vehicle_type=VehicleTypesEnum.AUTO),
        )

        # assert
        assert not repo_result.vehicle_types
        assert repo_result.total_count == 0

    @pytest.mark.asyncio
    async def test_get_vehicle_types__proper_call_vehicle_types_exist__return_expected(
        self,
        create_vehicle_type,
        db_session,
        get_vehicle_types_repo_input,
    ):
        # arrange
        vehicle_type = await create_vehicle_type(name='5т тент 90м3')
        await create_vehicle_type(name='Контейнер 20', vehicle_type=VehicleTypesEnum.CONTAINER)

        # act
        repo_result = await self.repo.get_vehicle_types(
            repo_input=get_vehicle_types_repo_input(vehicle_type=VehicleTypesEnum.AUTO),
        )

        # assert
        assert len(repo_result.vehicle_types) == 1
        assert repo_result.total_count == 1
        result_vehicle_type = repo_result.vehicle_types[0]
        assert result_vehicle_type.id == vehicle_type.id
        assert result_vehicle_type.name == '5т тент 90м3'
        assert result_vehicle_type.volume_uom == 'м3'
        assert result_vehicle_type.lifting_capacity_uom == 'т'
        assert result_vehicle_type.is_delivery_allowed is True
        assert result_vehicle_type.is_pickup_allowed is True
        assert result_vehicle_type.is_manipulator is False

    @pytest.mark.asyncio
    async def test_get_vehicle_types__search_by_name__return_expected(
        self,
        create_vehicle_type,
        db_session,
        get_vehicle_types_repo_input,
    ):
        # arrange
        matched = await create_vehicle_type(name='5т тент 90м3')
        await create_vehicle_type(name='10т рефрижератор')

        # act
        repo_result = await self.repo.get_vehicle_types(
            repo_input=get_vehicle_types_repo_input(
                vehicle_type=VehicleTypesEnum.AUTO,
                search_str='90м3',
            ),
        )

        # assert
        assert len(repo_result.vehicle_types) == 1
        assert repo_result.total_count == 1
        assert repo_result.vehicle_types[0].id == matched.id

    @pytest.mark.asyncio
    async def test_get_vehicle_types__search_by_body_type__return_expected(
        self,
        create_vehicle_type,
        db_session,
    ):
        # arrange
        curtain = await create_vehicle_type(name='5т 90м3', body_type=BodyTypesEnum.CURTAIN)  # CURTAIN - тент
        await create_vehicle_type(name='10т рефрижератор', body_type=BodyTypesEnum.REEFER)

        # act
        repo_input = GetVehicleTypesQuery(
            vehicle_type=VehicleTypeEnum.AUTO,
            pagination=PageSizePagination(page=1, size=100),
            search_str='тент',
        ).to_repo_input()
        repo_result = await self.repo.get_vehicle_types(repo_input=repo_input)

        # assert
        assert len(repo_result.vehicle_types) == 1
        assert repo_result.vehicle_types[0].id == curtain.id

    @pytest.mark.asyncio
    async def test_get_vehicle_types__archived_vehicle_types__excluded(
        self,
        create_vehicle_type,
        db_session,
        get_vehicle_types_repo_input,
    ):
        # arrange
        await create_vehicle_type(name='5т тент 90м3')
        await create_vehicle_type(name='10т рефрижератор', is_archived=True)

        # act
        repo_result = await self.repo.get_vehicle_types(
            repo_input=get_vehicle_types_repo_input(vehicle_type=VehicleTypesEnum.AUTO),
        )

        # assert
        assert len(repo_result.vehicle_types) == 1
        assert repo_result.total_count == 1
        assert repo_result.vehicle_types[0].name == '5т тент 90м3'

    @pytest.mark.asyncio
    async def test_get_vehicle_types__pagination__return_expected(
        self,
        create_vehicle_type,
        db_session,
        get_vehicle_types_repo_input,
    ):
        # arrange
        await create_vehicle_type(name='А')
        await create_vehicle_type(name='Б')
        await create_vehicle_type(name='В')

        # act
        repo_result = await self.repo.get_vehicle_types(
            repo_input=get_vehicle_types_repo_input(
                vehicle_type=VehicleTypesEnum.AUTO,
                page=2,
                size=2,
            ),
        )

        # assert
        assert repo_result.total_count == 3
        assert len(repo_result.vehicle_types) == 1
        assert repo_result.vehicle_types[0].name == 'В'

    @pytest.mark.asyncio
    async def test_get_vehicle_types__sort_by_name_desc__return_expected(
        self,
        create_vehicle_type,
        db_session,
        get_vehicle_types_repo_input,
    ):
        # arrange
        await create_vehicle_type(name='А')
        await create_vehicle_type(name='Я')

        # act
        repo_result = await self.repo.get_vehicle_types(
            repo_input=get_vehicle_types_repo_input(
                vehicle_type=VehicleTypesEnum.AUTO,
                sort_fields=[VehicleTypeSortingEnum.NAME_DESC],
            ),
        )

        # assert
        assert repo_result.total_count == 2
        assert repo_result.vehicle_types[0].name == 'Я'
        assert repo_result.vehicle_types[1].name == 'А'
