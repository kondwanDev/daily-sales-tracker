import pytest,pytest_asyncio
from sqlalchemy import select

from app.models.user import User
from tests.helpers.database import test_session_factory as session_factory

@pytest.mark.asyncio
async def test_register_user(client):

    #arrange
    payload = {
        "full_name" : "Test User",
        "username": "testuser",
        "password": "testpassword123",
    }

    # Act
    response = client.post ("/auth/register", json=payload)

    # asset the API response
    assert response.status_code==201

    data = response.json()
    assert data["username"] == "testuser"
    assert data["full_name"] == "Test User"

    # verify what was saved in postgreSQL
    async with session_factory () as session:
        result = await session.execute (
            select(User).where(User.username == payload["username"])
        )
        user = result.scalar_one_or_none()

        assert user is not None
        assert user.username == "testuser"
        assert user.password_hash != payload["password"]



def test_login_user(client):

    # Create a user that the login test can authenticate
    register_response = client.post(
        "/auth/register",
        json={
            "full_name": "Test User",
            "username": "testuser",
            "password": "testpassword123"
        }
    )

    assert register_response.status_code == 201

    # Now test login
    response = client.post(
        "/auth/login",
        data={
            "username": "testuser",
            "password": "testpassword123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"