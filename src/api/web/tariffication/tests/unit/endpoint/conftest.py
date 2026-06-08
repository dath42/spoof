import pytest
from fastapi.testclient import TestClient

from src.api.app import APIApplication
from src.api.app_pool import get_app_pool
from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.config import TarifficationApiApplicationConfig
from src.api.web.users.adapters.repo import UsersForReadInMemoryRepo
from src.app_pool import AppPool
from src.config import settings
from src.main import fastapi_app
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.logger import get_json_logger


@pytest.fixture
def tariffication_repo():
    repo = TarifficationForReadInMemoryRepo()
    yield repo
    repo.nomenclature_parents.clear()
    repo.nomenclatures_by_parent.clear()
    repo.vehicle_types.clear()
    repo.cartographic_polygon_dto_list.clear()


@pytest.fixture
def users_repo():
    repo = UsersForReadInMemoryRepo()
    yield repo
    repo.objects.clear()


@pytest.fixture
def test_client(tariffication_repo, users_repo) -> TestClient:
    logger = get_json_logger()
    api_app = APIApplication(
        logger=logger,
        uow=AsyncInMemoryUnitOfWork(),
        tariffication_repo=tariffication_repo,
        tariffication_api_config=TarifficationApiApplicationConfig(
            max_nesting_depth=settings.tariffication_dictionaries.max_nesting_depth,
        ),
        users_repo=users_repo,
    )
    test_app_pool = AppPool(logger=logger)
    test_app_pool.applications[APIApplication] = api_app
    fastapi_app.dependency_overrides[get_app_pool] = lambda: test_app_pool

    return TestClient(fastapi_app, raise_server_exceptions=False)
