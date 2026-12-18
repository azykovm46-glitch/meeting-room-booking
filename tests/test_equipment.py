import os
from uuid import uuid4

import httpx
import pytest
import pytest_asyncio


pytestmark = pytest.mark.asyncio

BASE_URL = os.getenv(
    "BASE_URL",
    "http://127.0.0.1:8000/api/v1"
)


@pytest_asyncio.fixture
async def client():
    async with httpx.AsyncClient(
        base_url=BASE_URL,
        timeout=10
    ) as client:
        yield client


async def get_headers(client, username):
    response = await client.post(
        "/auth/token",
        json={
            "username": username,
            "password": f"{username}-secret"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def admin_headers(client):
    return await get_headers(client, "admin")


@pytest_asyncio.fixture
async def user_headers(client):
    return await get_headers(client, "alice")


@pytest_asyncio.fixture
async def equipment(client, admin_headers):
    response = await client.post(
        "/equipment",
        headers=admin_headers,
        json={"name": f"Equipment-{uuid4().hex}"}
    )

    assert response.status_code == 201

    return response.json()


@pytest_asyncio.fixture
async def room(client, admin_headers):
    response = await client.post(
        "/resources",
        headers=admin_headers,
        json={
            "name": f"Room-{uuid4().hex}",
            "capacity": 10
        }
    )

    assert response.status_code == 201

    return response.json()


async def test_create_equipment(client, admin_headers):
    name = f"Projector-{uuid4().hex}"

    response = await client.post(
        "/equipment",
        headers=admin_headers,
        json={"name": name}
    )

    assert response.status_code == 201
    assert response.json()["name"] == name
    assert "id" in response.json()
    assert "created_at" in response.json()


async def test_duplicate_equipment(
    client, admin_headers, equipment
):
    response = await client.post(
        "/equipment",
        headers=admin_headers,
        json={"name": equipment["name"]}
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == (
        "EQUIPMENT_ALREADY_EXISTS"
    )


async def test_user_cannot_create_equipment(
    client, user_headers
):
    response = await client.post(
        "/equipment",
        headers=user_headers,
        json={"name": f"Board-{uuid4().hex}"}
    )

    assert response.status_code == 403


async def test_anonymous_access_denied(client):
    response = await client.get("/equipment")

    assert response.status_code == 401


async def test_empty_equipment_name(
    client, admin_headers
):
    response = await client.post(
        "/equipment",
        headers=admin_headers,
        json={"name": "   "}
    )

    assert response.status_code == 422


async def test_list_equipment(
    client, user_headers, equipment
):
    response = await client.get(
        "/equipment",
        headers=user_headers
    )

    assert response.status_code == 200

    items = response.json()["data"]

    assert any(
        item["id"] == equipment["id"]
        for item in items
    )


async def test_attach_equipment(
    client, admin_headers, user_headers, room, equipment
):
    url = f"/resources/{room['id']}/equipment"

    response = await client.post(
        url,
        headers=admin_headers,
        json={"equipment_id": equipment["id"]}
    )

    assert response.status_code == 201

    result = await client.get(
        url,
        headers=user_headers
    )

    assert result.status_code == 200
    assert result.json()["data"][0]["id"] == equipment["id"]


async def test_duplicate_attachment(
    client, admin_headers, room, equipment
):
    url = f"/resources/{room['id']}/equipment"

    data = {"equipment_id": equipment["id"]}

    first = await client.post(
        url,
        headers=admin_headers,
        json=data
    )

    assert first.status_code == 201

    second = await client.post(
        url,
        headers=admin_headers,
        json=data
    )

    assert second.status_code == 409
    assert second.json()["error"]["code"] == (
        "EQUIPMENT_ALREADY_ASSIGNED"
    )


async def test_filter_rooms_by_equipment(
    client, admin_headers, user_headers, room, equipment
):
    response = await client.post(
        f"/resources/{room['id']}/equipment",
        headers=admin_headers,
        json={"equipment_id": equipment["id"]}
    )

    assert response.status_code == 201

    result = await client.get(
        "/resources",
        headers=user_headers,
        params={"equipment_id": equipment["id"]}
    )

    assert result.status_code == 200

    body = result.json()

    assert body["pagination"]["total"] == 1
    assert body["data"][0]["id"] == room["id"]


async def test_remove_equipment(
    client, admin_headers, room, equipment
):
    url = f"/resources/{room['id']}/equipment"

    created = await client.post(
        url,
        headers=admin_headers,
        json={"equipment_id": equipment["id"]}
    )

    assert created.status_code == 201

    response = await client.delete(
        f"{url}/{equipment['id']}",
        headers=admin_headers
    )

    assert response.status_code == 204

    result = await client.get(
        url,
        headers=admin_headers
    )

    assert result.status_code == 200
    assert result.json()["data"] == []