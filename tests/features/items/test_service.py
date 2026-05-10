from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from app.features.items.models import Item
from app.features.items.repository import ItemRepository
from app.features.items.schemas import ItemCreate, ItemUpdate
from app.features.items.service import ItemService


@pytest.fixture
def mock_repo() -> MagicMock:
    return MagicMock(spec=ItemRepository)


@pytest.fixture
def service(mock_repo: MagicMock) -> ItemService:
    return ItemService(repository=mock_repo)


def _make_item(**kwargs) -> Item:
    item = Item()
    item.id = kwargs.get("id", 1)
    item.title = kwargs.get("title", "Test")
    item.description = kwargs.get("description", None)
    item.is_active = kwargs.get("is_active", True)
    return item


def test_get_item_found(service: ItemService, mock_repo: MagicMock):
    mock_repo.get.return_value = _make_item(id=1, title="Found")
    result = service.get_item(1)
    assert result.title == "Found"
    mock_repo.get.assert_called_once_with(1)


def test_get_item_not_found_raises_404(service: ItemService, mock_repo: MagicMock):
    mock_repo.get.return_value = None
    with pytest.raises(HTTPException) as exc_info:
        service.get_item(999)
    assert exc_info.value.status_code == 404


def test_list_items_returns_paginated(service: ItemService, mock_repo: MagicMock):
    items = [_make_item(id=i, title=f"Item {i}") for i in range(3)]
    mock_repo.list.return_value = items
    mock_repo.count.return_value = 3

    result = service.list_items(skip=0, limit=10)

    assert result.total == 3
    assert result.skip == 0
    assert result.limit == 10
    assert len(result.items) == 3
    mock_repo.list.assert_called_once_with(skip=0, limit=10)


def test_create_item(service: ItemService, mock_repo: MagicMock):
    data = ItemCreate(title="New", description="Desc")
    mock_repo.create.return_value = _make_item(title="New")

    result = service.create_item(data)

    assert result.title == "New"
    mock_repo.create.assert_called_once_with({"title": "New", "description": "Desc", "is_active": True})


def test_update_item_found(service: ItemService, mock_repo: MagicMock):
    existing = _make_item(id=1, title="Old")
    updated = _make_item(id=1, title="New")
    mock_repo.get.return_value = existing
    mock_repo.update.return_value = updated

    result = service.update_item(1, ItemUpdate(title="New"))

    assert result.title == "New"
    mock_repo.update.assert_called_once_with(existing, {"title": "New"})


def test_update_item_not_found_raises_404(service: ItemService, mock_repo: MagicMock):
    mock_repo.get.return_value = None
    with pytest.raises(HTTPException) as exc_info:
        service.update_item(999, ItemUpdate(title="X"))
    assert exc_info.value.status_code == 404


def test_delete_item_found(service: ItemService, mock_repo: MagicMock):
    item = _make_item(id=1)
    mock_repo.get.return_value = item

    service.delete_item(1)

    mock_repo.delete.assert_called_once_with(item)


def test_delete_item_not_found_raises_404(service: ItemService, mock_repo: MagicMock):
    mock_repo.get.return_value = None
    with pytest.raises(HTTPException) as exc_info:
        service.delete_item(999)
    assert exc_info.value.status_code == 404
