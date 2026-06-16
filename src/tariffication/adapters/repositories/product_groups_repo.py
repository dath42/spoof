from datetime import datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import load_only, selectinload

from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.domain.dto.repo_dto import ObjectsExistRepoOutput
from src.tariffication.adapters.db.models.reference_books import Nomenclature, ProductGroup
from src.tariffication.domain.product_groups.repo import ProductGroupsAbstractRepo
from src.tariffication.domain.product_groups.repo_dto import CreateProductGroupRepoInput, ProductGroupRepoOutput


class ProductGroupsAlchemyRepo(ProductGroupsAbstractRepo, AlchemyBaseRepo):
    async def create(self, dto: CreateProductGroupRepoInput) -> ProductGroupRepoOutput:
        repo_product_group = ProductGroup(
            name=dto.name,
            is_all_products_required=dto.is_all_products_in_group_required,
            parent_id=dto.parent_id,
            is_archived=False,
            is_external=dto.is_external,
            guid=uuid4(),
        )
        async with self.session_manager.use_session() as session:
            repo_nomenclatures = (
                await session.scalars(
                    select(Nomenclature).where(
                        Nomenclature.id.in_(dto.nomenclature_ids),
                        Nomenclature.is_archived.is_(False),
                    )
                )
            ).all()
            session.add(repo_product_group)
            repo_product_group.nomenclatures = repo_nomenclatures
            await session.flush()
        return ProductGroupRepoOutput(
            id=repo_product_group.id,
            name=repo_product_group.name,
            is_all_products_required=repo_product_group.is_all_products_required,
            parent_id=repo_product_group.parent_id,
            is_external=repo_product_group.is_external,
            is_archived=repo_product_group.is_archived,
            guid=repo_product_group.guid,
            created_at=repo_product_group.created_at,
            nomenclature_ids=tuple([repo_nomenclature.id for repo_nomenclature in repo_product_group.nomenclatures]),
        )

    async def is_product_group_with_parent_and_nomenclatures_exists(
        self,
        name: str,
        parent_id: int,
        nomenclature_ids: set[int],
    ) -> ObjectsExistRepoOutput:
        stmt = (
            select(ProductGroup)
            .options(
                load_only(ProductGroup.id, ProductGroup.name),
                selectinload(ProductGroup.nomenclatures).load_only(Nomenclature.id),
            )
            .where(
                ProductGroup.name == name,
                ProductGroup.parent_id == parent_id,
                ProductGroup.is_archived.is_(False),
            )
        )
        is_exist = False
        async with self.session_manager.use_session() as session:
            repo_product_groups = await session.scalars(stmt)
            for repo_product_group in repo_product_groups:
                if nomenclature_ids == {repo_nomenclature.id for repo_nomenclature in repo_product_group.nomenclatures}:
                    is_exist = True
        return ObjectsExistRepoOutput(is_exist=is_exist, missing_ids=None)

    async def is_nomenclatures_exists(self, ids: tuple[int, ...]) -> ObjectsExistRepoOutput:
        return await self.objects_exist(
            Nomenclature.is_archived.is_(False),
            model=Nomenclature,
            ids=list(ids),
        )


class ProductGroupsInMemoryRepo(ProductGroupsAbstractRepo):
    def __init__(self):
        self.objects: list[ProductGroupRepoOutput] = []
        self.nomenclatures: list[int] = []

    async def create(self, dto: CreateProductGroupRepoInput) -> ProductGroupRepoOutput:
        result = ProductGroupRepoOutput(
            id=len(self.objects) + 1,
            name=dto.name,
            is_all_products_required=dto.is_all_products_in_group_required,
            parent_id=dto.parent_id,
            is_external=dto.is_external,
            is_archived=False,
            guid=uuid4(),
            created_at=datetime.utcnow(),
            nomenclature_ids=dto.nomenclature_ids,
        )
        self.objects.append(result)
        return result

    async def is_product_group_with_parent_and_nomenclatures_exists(
        self,
        name: str,
        parent_id: int,
        nomenclature_ids: set[int],
    ) -> ObjectsExistRepoOutput:
        repo_product_group = next(
            (
                repo_product_group
                for repo_product_group in self.objects
                if all(
                    [
                        repo_product_group.name == name,
                        repo_product_group.parent_id == parent_id,
                        set(repo_product_group.nomenclature_ids) == nomenclature_ids,
                    ]
                )
            ),
            None,
        )
        return ObjectsExistRepoOutput(is_exist=repo_product_group is not None, missing_ids=None)

    async def is_nomenclatures_exists(self, ids: tuple[int, ...]) -> ObjectsExistRepoOutput:
        not_existed_nomenclatures = tuple(
            [nomenclature_id for nomenclature_id in ids if nomenclature_id not in self.nomenclatures]
        )
        return ObjectsExistRepoOutput(
            is_exist=len(not_existed_nomenclatures) == 0,
            missing_ids=not_existed_nomenclatures,
        )
