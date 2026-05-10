import pytest
from sqlalchemy.orm import Session

from app.features.items.models import Item
from app.features.items.repository import ItemRepository


@pytest.fixture
def repo(db_session: Session) -> ItemRepository:
    return ItemRepository(db=db_session)


def test_create(repo: ItemRepository):
    item = repo.create({"title": "Test", "description": "Desc", "is_active": True})
    assert item.id is not None
    assert item.title == "Test"


def test_get_existing(repo: ItemRepository):
    created = repo.create({"title": "Get Me"})
    fetched = repo.get(created.id)
    assert fetched is not None
    assert fetched.title == "Get Me"


def test_get_missing_returns_none(repo: ItemRepository):
    assert repo.get(9999) is None


def test_list_empty(repo: ItemRepository):
    assert repo.list() == []


def test_list_returns_all(repo: ItemRepository):
    repo.create({"title": "A"})
    repo.create({"title": "B"})
    assert len(repo.list()) == 2


def test_list_pagination(repo: ItemRepository):
    for i in range(5):
        repo.create({"title": f"Item {i}"})
    page = repo.list(skip=2, limit=2)
    assert len(page) == 2


def test_count(repo: ItemRepository):
    repo.create({"title": "One"})
    repo.create({"title": "Two"})
    assert repo.count() == 2


def test_update(repo: ItemRepository):
    item = repo.create({"title": "Old"})
    updated = repo.update(item, {"title": "New"})
    assert updated.title == "New"


def test_delete(repo: ItemRepository):
    item = repo.create({"title": "Delete Me"})
    repo.delete(item)
    assert repo.get(item.id) is None


def test_get_by_title_found(repo: ItemRepository):
    repo.create({"title": "Unique Title"})
    result = repo.get_by_title("Unique Title")
    assert result is not None
    assert result.title == "Unique Title"


def test_get_by_title_missing_returns_none(repo: ItemRepository):
    assert repo.get_by_title("Ghost") is None
