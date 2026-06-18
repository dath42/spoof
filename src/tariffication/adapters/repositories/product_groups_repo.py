from dataclasses import asdict, replace
from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import select, update
from sqlalchemy.orm import load_only, selectinload

from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.domain.dto.repo_dto import ObjectsExistRepoOutput
from src.tariffication.adapters.db.models.reference_books import Nomenclature, ProductGroup, ProductGroupParent
from src.tariffication.domain.exceptions import ProductGroupNotFoundException
from src.tariffication.domain.product_groups.exceptions import ProductGroupParentNotFoundException
from src.tariffication.domain.product_groups.repo import ProductGroupsAbstractRepo
from src.tariffication.domain.product_groups.repo_dto import (
    CreateProductGroupParentRepoInput,
    CreateProductGroupRepoInput,
    ProductGroupParentRepoOutput,
    ProductGroupRepoOutput,
    UpdateProductGroupParentRepoInput,
    UpdateProductGroupRepoInput,
    UpdateProductGroupRepoOutput,
)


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
        async with self.session_manager.use_transaction() as session:
            repo_nomenclatures = (
                await session.scalars(
                    select(Nomenclature)
                    .options(load_only(Nomenclature.id))
                    .where(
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

    async def get_by_id(self, product_group_id: int) -> ProductGroupRepoOutput:
        stmt = (
            select(ProductGroup)
            .options(
                load_only(
                    ProductGroup.id,
                    ProductGroup.name,
                    ProductGroup.is_all_products_required,
                    ProductGroup.parent_id,
                    ProductGroup.is_archived,
                    ProductGroup.is_external,
                    ProductGroup.guid,
                    ProductGroup.created_at,
                ),
                selectinload(ProductGroup.nomenclatures).load_only(Nomenclature.id),
            )
            .where(ProductGroup.id == product_group_id)
        )
        async with self.session_manager.use_session() as session:
            repo_product_group = await session.scalar(stmt)
        if repo_product_group is None:
            raise ProductGroupNotFoundException(message=f'Группа товаров id={product_group_id} не найдена')
        return ProductGroupRepoOutput(
            id=repo_product_group.id,
            name=repo_product_group.name,
            is_all_products_required=repo_product_group.is_all_products_required,
            parent_id=repo_product_group.parent_id,
            is_archived=repo_product_group.is_archived,
            is_external=repo_product_group.is_external,
            guid=repo_product_group.guid,
            created_at=repo_product_group.created_at,
            nomenclature_ids=tuple([repo_nomenclature.id for repo_nomenclature in repo_product_group.nomenclatures]),
        )

    async def update(self, dto: UpdateProductGroupRepoInput) -> UpdateProductGroupRepoOutput:
        stmt = (
            update(ProductGroup)
            .where(ProductGroup.id == dto.id)
            .values(
                **{k: v for k, v in asdict(dto).items() if v is not None and k != 'nomenclature_ids'},
            )
        )
        async with self.session_manager.use_transaction() as session:
            await session.execute(stmt)
            repo_product_group = await session.scalar(
                select(ProductGroup)
                .options(
                    load_only(
                        ProductGroup.id,
                        ProductGroup.name,
                        ProductGroup.is_all_products_required,
                        ProductGroup.parent_id,
                        ProductGroup.is_archived,
                        ProductGroup.is_external,
                        ProductGroup.guid,
                        ProductGroup.updated_at,
                    ),
                    selectinload(ProductGroup.nomenclatures).load_only(Nomenclature.id),
                )
                .where(ProductGroup.id == dto.id)
            )
            if dto.nomenclature_ids:
                repo_nomenclatures = (
                    await session.scalars(
                        select(Nomenclature)
                        .options(load_only(Nomenclature.id))
                        .where(
                            Nomenclature.id.in_(dto.nomenclature_ids),
                            Nomenclature.is_archived.is_(False),
                        )
                    )
                ).all()
                repo_product_group.nomenclatures = repo_nomenclatures
            return UpdateProductGroupRepoOutput(
                id=repo_product_group.id,
                name=repo_product_group.name,
                is_all_products_required=repo_product_group.is_all_products_required,
                parent_id=repo_product_group.parent_id,
                is_external=repo_product_group.is_external,
                is_archived=repo_product_group.is_archived,
                guid=repo_product_group.guid,
                updated_at=repo_product_group.updated_at,
                nomenclature_ids=[repo_nomenclature.id for repo_nomenclature in repo_product_group.nomenclatures],
            )

    async def create_parent(self, dto: CreateProductGroupParentRepoInput) -> ProductGroupParentRepoOutput:
        repo_product_group_parent = ProductGroupParent(
            name=dto.name,
            parent_id=dto.parent_id,
            is_archived=False,
            nested_depth=dto.nested_depth,
            guid=uuid4(),
        )
        async with self.session_manager.use_transaction() as session:
            session.add(repo_product_group_parent)
            await session.flush()
        return ProductGroupParentRepoOutput(
            id=repo_product_group_parent.id,
            guid=repo_product_group_parent.guid,
            created_at=repo_product_group_parent.created_at,
            updated_at=repo_product_group_parent.updated_at,
            name=repo_product_group_parent.name,
            parent_id=repo_product_group_parent.parent_id,
            nested_depth=repo_product_group_parent.nested_depth,
        )

    async def update_parent(self, dto: UpdateProductGroupParentRepoInput) -> ProductGroupParentRepoOutput:
        stmt = (
            update(ProductGroupParent)
            .where(ProductGroupParent.id == dto.id)
            .values(
                **{k: v for k, v in asdict(dto).items() if v is not None and k != 'id'},
            )
        )
        async with self.session_manager.use_transaction() as session:
            await session.execute(stmt)
            repo_product_group_parent = await session.scalar(
                select(ProductGroupParent)
                .options(
                    load_only(
                        ProductGroupParent.id,
                        ProductGroupParent.guid,
                        ProductGroupParent.created_at,
                        ProductGroupParent.updated_at,
                        ProductGroupParent.name,
                        ProductGroupParent.parent_id,
                        ProductGroupParent.nested_depth,
                    ),
                )
                .where(ProductGroupParent.id == dto.id)
            )
        return ProductGroupParentRepoOutput(
            id=repo_product_group_parent.id,
            guid=repo_product_group_parent.guid,
            created_at=repo_product_group_parent.created_at,
            updated_at=repo_product_group_parent.updated_at,
            name=repo_product_group_parent.name,
            parent_id=repo_product_group_parent.parent_id,
            nested_depth=repo_product_group_parent.nested_depth,
        )

    async def get_product_group_parent(self, parent_id: int) -> ProductGroupParentRepoOutput:
        stmt = (
            select(ProductGroupParent)
            .options(
                load_only(
                    ProductGroupParent.id,
                    ProductGroupParent.guid,
                    ProductGroupParent.created_at,
                    ProductGroupParent.updated_at,
                    ProductGroupParent.name,
                    ProductGroupParent.parent_id,
                    ProductGroupParent.nested_depth,
                ),
            )
            .where(ProductGroupParent.id == parent_id)
        )
        async with self.session_manager.use_session() as session:
            repo_product_group_parent = await session.scalar(stmt)
            if repo_product_group_parent is None:
                raise ProductGroupParentNotFoundException(message=f'Папка группы товаров id={parent_id} не найдена')
        return ProductGroupParentRepoOutput(
            id=repo_product_group_parent.id,
            guid=repo_product_group_parent.guid,
            created_at=repo_product_group_parent.created_at,
            updated_at=repo_product_group_parent.updated_at,
            name=repo_product_group_parent.name,
            parent_id=repo_product_group_parent.parent_id,
            nested_depth=repo_product_group_parent.nested_depth,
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
        self.objects: dict[int, ProductGroupRepoOutput] = {}
        self.nomenclatures: list[int] = []
        self.parents: dict[int, ProductGroupParentRepoOutput] = {}

    async def get_by_id(self, product_group_id: int) -> ProductGroupRepoOutput:
        result = self.objects.get(product_group_id)
        if result is None:
            raise ProductGroupNotFoundException(message=f'Группа товаров id={product_group_id} не найдена')
        return result

    async def update(self, dto: UpdateProductGroupRepoInput) -> UpdateProductGroupRepoOutput:
        product_group = await self.get_by_id(product_group_id=dto.id)
        updated_at = datetime.now(UTC)
        updated_product_group = ProductGroupRepoOutput(
            **{k: v if v is not None else getattr(product_group, k) for k, v in asdict(dto).items()},
            is_external=product_group.is_external,
            guid=product_group.guid,
            created_at=product_group.created_at,
        )
        self.objects[updated_product_group.id] = updated_product_group
        return UpdateProductGroupRepoOutput(
            id=updated_product_group.id,
            name=updated_product_group.name,
            is_all_products_required=updated_product_group.is_all_products_required,
            parent_id=updated_product_group.parent_id,
            is_external=updated_product_group.is_external,
            is_archived=updated_product_group.is_archived,
            guid=updated_product_group.guid,
            updated_at=updated_at,
            nomenclature_ids=updated_product_group.nomenclature_ids,
        )

    async def create(self, dto: CreateProductGroupRepoInput) -> ProductGroupRepoOutput:
        result = ProductGroupRepoOutput(
            id=len(self.objects) + 1,
            name=dto.name,
            is_all_products_required=dto.is_all_products_in_group_required,
            parent_id=dto.parent_id,
            is_external=dto.is_external,
            is_archived=False,
            guid=uuid4(),
            created_at=datetime.now(UTC),
            nomenclature_ids=dto.nomenclature_ids,
        )
        self.objects[result.id] = result
        return result

    async def create_parent(self, dto: CreateProductGroupParentRepoInput) -> ProductGroupParentRepoOutput:
        repo_parent = ProductGroupParentRepoOutput(
            id=len(self.parents) + 1,
            guid=uuid4(),
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            parent_id=dto.parent_id,
            name=dto.name,
            nested_depth=dto.nested_depth,
        )
        self.parents[len(self.parents) + 1] = repo_parent
        return repo_parent

    async def update_parent(self, dto: UpdateProductGroupParentRepoInput) -> ProductGroupParentRepoOutput:
        repo_parent = await self.get_product_group_parent(parent_id=dto.id)
        self.parents[dto.id] = replace(
            repo_parent,
            **{k: v for k, v in asdict(dto).items() if v is not None},
            updated_at=datetime.now(UTC),
        )
        return self.parents[dto.id]

    async def get_product_group_parent(self, parent_id: int) -> ProductGroupParentRepoOutput:
        parent_dto = self.parents.get(parent_id)
        if parent_dto is None:
            raise ProductGroupParentNotFoundException(message=f'Папка группы товаров id={parent_id} не найдена')
        return parent_dto

    async def is_product_group_with_parent_and_nomenclatures_exists(
        self,
        name: str,
        parent_id: int,
        nomenclature_ids: set[int],
    ) -> ObjectsExistRepoOutput:
        repo_product_group = next(
            (
                repo_product_group
                for repo_product_group in self.objects.values()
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
