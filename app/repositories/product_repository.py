from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product


class ProductRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_product_by_name(
        self,
        name: str,
    ) -> Product | None:

        statement = select(Product).where(
            func.lower(Product.name) == func.lower(name),
            Product.is_deleted.is_(False),
        )

        result = await self.session.execute(statement)

        existing_product = result.scalar_one_or_none()

        return existing_product

    async def create_product(
        self,
        product: dict,
    ) -> Product:

        new_product = Product(
            name=product["name"],
            category=product["category"],
            default_price=product["default_price"],
        )

        self.session.add(new_product)

        await self.session.flush()

        return new_product

    async def update_product(
        self,
        product_id: int,
        product_data: dict,
    ) -> Product | None:

        product = await self.session.get(Product, product_id)

        if product is None:
            return None

        product.name = product_data["name"]
        product.category = product_data["category"]
        product.default_price = product_data["default_price"]

        await self.session.flush()

        return product

    async def soft_delete_product(
        self,
        product_id: int,
    ) -> bool:

        product = await self.session.get(Product, product_id)

        if product is None:
            return False

        if product.is_deleted:
            return False

        product.is_deleted = True

        await self.session.flush()

        return True

    async def get_product_by_id(
        self,
        product_id: int,
    ) -> Product | None:

        statement = select (Product).where (
            Product.id == product_id,
            Product.is_deleted.is_(False),
        )

        product = await self.session.execute(statement)

        return product.scalar_one_or_none()

    async def get_other_product_by_name(
        self,
        name: str,
        product_id: int,
    ) -> Product | None:

        """
        Find another product with the same name.
        Ignore the product currently being updated.
        """

        statement = select(Product).where(
            func.lower(Product.name) == func.lower(name),
            Product.id != product_id,
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def get_products(
        self,
        name: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Product]:

        if name:
            statement = select(Product).where(
                Product.name.ilike(f"%{name}%"),
                Product.is_deleted.is_(False),
            ).order_by(
                Product.id,
            ).limit(
                limit,
            ).offset(
                offset,
            )

        else:
            statement = select(Product).where(
                Product.is_deleted.is_(False),
            ).order_by(
                Product.id,
            ).limit(
                limit,
            ).offset(
                offset,
            )

        result = await self.session.execute(statement)

        return result.scalars().all()