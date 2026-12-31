from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update,select

from app.models.sales import Sale
from app.models.sale_item import SaleItem
from app.models.product import Product


class SaleRepository:

    def __init__(self, session:AsyncSession):
        self.session = session

    async def create_sale(self, user_id: int) -> Sale :

        new_sale = Sale (user_id = user_id)

        self.session.add (new_sale)

        await self.session.flush ()

        return new_sale

       

    async def add_sale_item(
    self,
    sale_id: int,
    product_id: int,
    quantity: int,
    selling_price: Decimal
) -> SaleItem:

     new_item = SaleItem(
        sale_id = sale_id,
        product_id = product_id,
        quantity = quantity,
        selling_price = selling_price
     )

     self.session.add (new_item)

     await self.session.flush ()

     return new_item


    async def update_sale_total(
        self,
        sale_id: int,
        total_amount: Decimal
) -> Sale:

        statement = (
           update (Sale)
           .where (Sale.id == sale_id)
           .values (total_amount = total_amount)
           .returning (Sale)
        )

        result = await self.session.execute (statement)

        return result.scalar_one ()


        
    async def product_exists(self, product_id: int) -> bool:

        statement = (
           select (Product.id)
           .where (Product.id == product_id, 
                   Product.is_deleted.is_(False))

        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none() is not None


    async def get_sales(
    self,
    user_id: int,
    limit: int = 10,
    offset: int = 0
) -> list[Sale]:

      statement = (
         select (Sale)
         .where (Sale.user_id == user_id)
         .order_by (Sale.sale_date.desc(), Sale.id.desc())
         .limit (limit)
         .offset (offset)
      )

      result = await self.session.execute (statement)

      return result.scalars().all()



    async def get_sale_by_id(
    self,
    sale_id: int,
    user_id: int
) -> list:

     statement = (
        select (
           Sale.id,
           Sale.total_amount,
           Sale.sale_date,
           SaleItem.product_id,
           SaleItem.quantity,
           SaleItem.selling_price,
           Product.name.label("product_name"), # == As "product_name"
           Product.default_price
        )
        .select_from (Sale)
        .join (SaleItem, Sale.id == SaleItem.sale_id)
        .join (Product, SaleItem.product_id == Product.id)
        .where(
           Sale.id == sale_id,
           Sale.user_id == user_id
        )
        .order_by (SaleItem.id)

     )

     result = await self.session.execute (statement)

     return result.mappings().all()

     