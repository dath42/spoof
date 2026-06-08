import pytest

from src.api.web.tariffication.adapters.repositories.cartographic_polygons import (
    CartographicPolygonsForReadInMemoryRepo,
)
from src.api.web.tariffication.application.actions.get_cartographic_polygon.action import GetCartographicPolygonAction
from src.api.web.tariffication.application.actions.get_cartographic_polygon.query import GetCartographicPolygonQuery
from src.api.web.tariffication.application.actions.get_cartographic_polygon.result import GetCartographicPolygonResult
from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
    CartographicPolygonDeliveryPlaceRepoDTO,
    CartographicPolygonParentRepoDTO,
    CartographicPolygonRepoOutput,
)
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.domain.exceptions import NotFoundException


class TestGetCartographicPolygonAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = CartographicPolygonsForReadInMemoryRepo()
        self.action = GetCartographicPolygonAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_execute_query__proper_call__returned_expected(self):
        # arrange
        cartographic_polygon_id = 1
        self.repo.cartographic_polygon_dto_list.clear()
        existing_record = CartographicPolygonRepoOutput(
            id=cartographic_polygon_id,
            name='name',
            priority=4,
            polygon=(('39.88728552138921', '43.48970585633234'), ('39.98238592422051', '43.492455392335785')),
            is_archived=False,
            delivery_place=CartographicPolygonDeliveryPlaceRepoDTO(id=11, name='delivery_place'),
            parent=CartographicPolygonParentRepoDTO(id=22, name='parent'),
        )
        self.repo.cartographic_polygon_dto_list.append(existing_record)
        query = GetCartographicPolygonQuery(id=cartographic_polygon_id)

        # act
        action_result: GetCartographicPolygonResult = await self.action.execute_query(query=query)

        # assert
        assert action_result.id == cartographic_polygon_id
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
        self.repo.cartographic_polygon_dto_list.clear()
        cartographic_polygon_id = 1
        query = GetCartographicPolygonQuery(id=cartographic_polygon_id)

        # act
        with pytest.raises(NotFoundException) as exc:
            await self.action.execute_query(query=query)

        # assert
        assert exc.value.code is None
        assert str(exc.value) == f'Картографический полигон id: {cartographic_polygon_id} не найден.'
