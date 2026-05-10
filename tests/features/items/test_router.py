from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.common.schemas.response import PaginatedResponse
from app.features.items.models import Item
from app.features.items.router import get_item_service
from app.features.items.service import ItemService
from app.main import app


def _make_item(**kwargs) -> Item:
    item = Item()
    item.id = kwargs.get("id", 1)
    item.title = kwargs.get("title", "Test")
    item.description = kwargs.get("description", None)
    item.is_active = kwargs.get("is_active", True)
    item.created_at = None
    item.updated_at = None
    return item


@pytest.fixture
def mock_service() -> MagicMock:
    return MagicMock(spec=ItemService)


@pytest.fixture
def client(mock_service: MagicMock) -> TestClient:
    app.dependency_overrides[get_item_service] = lambda: mock_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_health_check(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_items(client: TestClient, mock_service: MagicMock):
    items = [_make_item(id=i, title=f"Item {i}") for i in range(2)]
    mock_service.list_items.return_value = PaginatedResponse(
        items=items, total=2, skip=0, limit=100
    )
    response = client.get("/items/")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert len(body["items"]) == 2


def test_list_items_with_pagination_params(client: TestClient, mock_service: MagicMock):
    mock_service.list_items.return_value = PaginatedResponse(items=[], total=0, skip=5, limit=10)
    client.get("/items/?skip=5&limit=10")
    mock_service.list_items.assert_called_once_with(skip=5, limit=10)


def test_get_item_found(client: TestClient, mock_service: MagicMock):
    mock_service.get_item.return_value = _make_item(id=1, title="Found")
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json()["title"] == "Found"


def test_get_item_not_found(client: TestClient, mock_service: MagicMock):
    mock_service.get_item.side_effect = HTTPException(status_code=404, detail="Item not found")
    response = client.get("/items/999")
    assert response.status_code == 404


def test_create_item(client: TestClient, mock_service: MagicMock):
    mock_service.create_item.return_value = _make_item(id=1, title="New Item")
    response = client.post("/items/", json={"title": "New Item"})
    assert response.status_code == 201
    assert response.json()["title"] == "New Item"


def test_create_item_missing_title(client: TestClient, mock_service: MagicMock):
    response = client.post("/items/", json={"description": "No title"})
    assert response.status_code == 422


def test_update_item(client: TestClient, mock_service: MagicMock):
    mock_service.update_item.return_value = _make_item(id=1, title="Updated")
    response = client.patch("/items/1", json={"title": "Updated"})
    assert response.status_code == 200
    assert response.json()["title"] == "Updated"


def test_update_item_not_found(client: TestClient, mock_service: MagicMock):
    mock_service.update_item.side_effect = HTTPException(status_code=404, detail="Item not found")
    response = client.patch("/items/999", json={"title": "Ghost"})
    assert response.status_code == 404


def test_delete_item(client: TestClient, mock_service: MagicMock):
    mock_service.delete_item.return_value = None
    response = client.delete("/items/1")
    assert response.status_code == 204


def test_delete_item_not_found(client: TestClient, mock_service: MagicMock):
    mock_service.delete_item.side_effect = HTTPException(status_code=404, detail="Item not found")
    response = client.delete("/items/999")
    assert response.status_code == 404
