from uuid import uuid4

import pytest

from src.api.web.tariffication.application.repo_dto.nomenclatures import NomenclaturesParentRepoDTO


@pytest.fixture
def nomenclatures_parent_repo_dto_factory():
    def _factory(
        name: str,
        children: list[NomenclaturesParentRepoDTO] | None = None,
    ) -> NomenclaturesParentRepoDTO:
        return NomenclaturesParentRepoDTO(
            id=uuid4().int,
            name=name,
            children=children or [],
        )

    return _factory
