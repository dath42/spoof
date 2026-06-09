import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_vehicle_types.action import GetVehicleTypesAction
from src.api.web.tariffication.application.actions.get_vehicle_types.query import GetVehicleTypesQuery
from src.api.web.tariffication.application.actions.get_vehicle_types.sorting_enum import VehicleTypeSortingEnum
from src.api.web.tariffication.common_enums import VehicleTypeEnum
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.domain.enums import BodyTypesEnum, VehicleTypesEnum


DEFAULT_PAGINATION = PageSizePagination(page=1, size=100)


class TestGetVehicleTypesAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadInMemoryRepo()
        self.action = GetVehicleTypesAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_read__proper_call_no_vehicle_types__return_empty(self):
        # act
        action_result = await self.action.read(
            query=GetVehicleTypesQuery(
                vehicle_type=VehicleTypeEnum.AUTO,
                pagination=DEFAULT_PAGINATION,
            ),
        )

        # assert
        assert not action_result.vehicle_types
        assert action_result.total_count == 0

    @pytest.mark.asyncio
    async def test_read__proper_call_vehicle_types_exist__return_expected(self, create_vehicle_type_repo_output_dto):
        # arrange
        vehicle_type = create_vehicle_type_repo_output_dto(name='5т тент')
        other_type = create_vehicle_type_repo_output_dto(
            name='Контейнер 20',
            vehicle_type=VehicleTypesEnum.CONTAINER,
        )
        self.repo.vehicle_types.extend([vehicle_type, other_type])

        # act
        action_result = await self.action.read(
            query=GetVehicleTypesQuery(
                vehicle_type=VehicleTypeEnum.AUTO,
                pagination=DEFAULT_PAGINATION,
            ),
        )

        # assert
        assert len(action_result.vehicle_types) == 1
        assert action_result.total_count == 1
        result_vehicle_type = action_result.vehicle_types[0]
        assert result_vehicle_type.id == vehicle_type.id
        assert result_vehicle_type.name == '5т тент'
        assert result_vehicle_type.volume_uom == 'м3'
        assert result_vehicle_type.lifting_capacity_uom == 'т'
        assert result_vehicle_type.is_manipulator is False

    @pytest.mark.asyncio
    async def test_read__search_by_name__return_expected(self, create_vehicle_type_repo_output_dto):
        # arrange
        vehicle_type = create_vehicle_type_repo_output_dto(name='5т тент 90м3')
        self.repo.vehicle_types.append(vehicle_type)
        self.repo.vehicle_types.append(create_vehicle_type_repo_output_dto(name='10т рефрижератор'))

        # act
        action_result = await self.action.read(
            query=GetVehicleTypesQuery(
                vehicle_type=VehicleTypeEnum.AUTO,
                pagination=DEFAULT_PAGINATION,
                search_str='90м3',
            ),
        )

        # assert
        assert len(action_result.vehicle_types) == 1
        assert action_result.total_count == 1
        assert action_result.vehicle_types[0].id == vehicle_type.id

    @pytest.mark.asyncio
    async def test_read__search_by_body_type_label__return_expected(self, create_vehicle_type_repo_output_dto):
        # arrange
        curtain = create_vehicle_type_repo_output_dto(
            name='5т тент 90м3',
            body_type=BodyTypesEnum.CURTAIN,
        )
        reefer = create_vehicle_type_repo_output_dto(
            name='10т рефрижератор',
            body_type=BodyTypesEnum.REEFER,
        )
        self.repo.vehicle_types.extend([curtain, reefer])

        # act
        action_result = await self.action.read(
            query=GetVehicleTypesQuery(
                vehicle_type=VehicleTypeEnum.AUTO,
                pagination=DEFAULT_PAGINATION,
                search_str='тент',
            ),
        )

        # assert
        assert len(action_result.vehicle_types) == 1
        assert action_result.total_count == 1
        assert action_result.vehicle_types[0].id == curtain.id

    @pytest.mark.asyncio
    async def test_read__archived_vehicle_type__excluded(self, create_vehicle_type_repo_output_dto):
        # arrange
        active = create_vehicle_type_repo_output_dto(name='5т тент')
        archived = create_vehicle_type_repo_output_dto(name='10т рефрижератор', is_archived=True)
        self.repo.vehicle_types.extend([active, archived])

        # act
        action_result = await self.action.read(
            query=GetVehicleTypesQuery(
                vehicle_type=VehicleTypeEnum.AUTO,
                pagination=DEFAULT_PAGINATION,
            ),
        )

        # assert
        assert len(action_result.vehicle_types) == 1
        assert action_result.total_count == 1
        assert action_result.vehicle_types[0].id == active.id

    @pytest.mark.asyncio
    async def test_read__pagination_second_page__return_expected(self, create_vehicle_type_repo_output_dto):
        # arrange
        self.repo.vehicle_types.extend(
            [
                create_vehicle_type_repo_output_dto(id=1, name='А'),
                create_vehicle_type_repo_output_dto(id=2, name='Б'),
                create_vehicle_type_repo_output_dto(id=3, name='В'),
            ],
        )

        # act
        action_result = await self.action.read(
            query=GetVehicleTypesQuery(
                vehicle_type=VehicleTypeEnum.AUTO,
                pagination=PageSizePagination(page=2, size=2),
            ),
        )

        # assert
        assert action_result.total_count == 3
        assert len(action_result.vehicle_types) == 1
        assert action_result.vehicle_types[0].name == 'В'

    @pytest.mark.asyncio
    async def test_read__sort_by_name_desc__return_expected(self, create_vehicle_type_repo_output_dto):
        # arrange
        self.repo.vehicle_types.extend(
            [
                create_vehicle_type_repo_output_dto(name='А'),
                create_vehicle_type_repo_output_dto(name='Я'),
            ],
        )

        # act
        action_result = await self.action.read(
            query=GetVehicleTypesQuery(
                vehicle_type=VehicleTypeEnum.AUTO,
                pagination=DEFAULT_PAGINATION,
                sort_fields=[VehicleTypeSortingEnum.NAME_DESC],
            ),
        )

        # assert
        assert action_result.total_count == 2
        assert action_result.vehicle_types[0].name == 'Я'
        assert action_result.vehicle_types[1].name == 'А'
