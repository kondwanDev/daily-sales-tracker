from fastapi import Depends
from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db import get_db

from app.repositories.user_repository import UserRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.sale_repository import SaleRepository
from app.repositories.report_repository import ReportRepository

from app.services.report_service import ReportService
from app.services.auth_service import AuthService
from app.services.product_service import ProductService 
from app.services.sale_service import SaleService
from app.unit_of_work.unit_of_work import UnitOfWork



def get_auth_service(session: Annotated[AsyncSession, Depends(get_db)]):

    repo = UserRepository(session)

    uow = UnitOfWork(session)
    
    return AuthService(repo, uow)


def get_product_service(session: Annotated[AsyncSession,Depends(get_db)]):

    repo = ProductRepository(session)

    uow = UnitOfWork(session)

    return ProductService(repo, uow)


def get_sale_service(session: Annotated[AsyncSession,Depends(get_db)]):

    repo = SaleRepository(session)

    uow = UnitOfWork(session)

    return SaleService(repo, uow)


def get_report_service(conn=Depends(get_db)):

    repo = ReportRepository(conn)

    return ReportService(repo)
