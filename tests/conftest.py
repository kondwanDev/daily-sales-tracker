
import pytest
from starlette.testclient import TestClient
from app.main import app
from app.dependencies.db import get_db
from tests.helpers.database import test_session_factory
from app.models.product import Product

from sqlalchemy import text
from tests.helpers.database import test_engine


async def override_get_db():
    async with test_session_factory() as session:
        yield session

@pytest.fixture
def client():

    # Tell FastAPI to use the test database dependency
    app.dependency_overrides[get_db] = override_get_db

    yield TestClient(app)

    # Remove the override after the test
    app.dependency_overrides.clear()

@pytest.fixture
def authenticated_client(client):

    # Create a user for this test
    client.post(
        "/auth/register",
        json={
            "full_name": "Test User",
            "username": "testuser",
            "password": "testpassword123"
        }
    )

    # Login and get the JWT
    response = client.post(
        "/auth/login",
        data={
            "username": "testuser",
            "password": "testpassword123"
        }
    )

    token = response.json()["access_token"]

    # Add the JWT to every request made with this client
    client.headers.update(
        {
            "Authorization": f"Bearer {token}"
        }
    )

    return client


@pytest.fixture
async def product():
    async with test_session_factory() as session:
        product = Product(
            name="Test Cup",
            category="Kitchen",
            default_price=500,
        )

        session.add(product)
        await session.commit()
        await session.refresh(product)

        return product

@pytest.fixture
async def second_product():
    async with test_session_factory() as session:
        product = Product(
            name="Test Plate",
            category="Kitchen",
            default_price=1000,
        )

        session.add(product)
        await session.commit()
        await session.refresh(product)

        return product


@pytest.fixture(autouse=True)
async def clean_database():
    yield

    async with test_engine.begin() as connection:
        await connection.execute(
            text("""
                TRUNCATE TABLE
                    sale_items,
                    sales,
                    products,
                    users
                RESTART IDENTITY
                CASCADE;
            """)
        )