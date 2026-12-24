import asyncio

from app.config.database import session_factory
from app.repositories.product_repository import ProductRepository


async def test():
    async with session_factory() as session:

        repo = ProductRepository(session)

        products = await repo.get_products()

        for product in products:
            print(
                product.id,
                product.name,
                product.default_price,
            )


asyncio.run(test())