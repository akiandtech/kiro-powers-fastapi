from fastapi import HTTPException, status

from app.features.items.models import Item
from app.features.items.repository import ItemRepository
from app.features.items.schemas import ItemCreate, ItemUpdate
from app.common.schemas.response import PaginatedResponse, ErrorDetail


class ItemService:
    def __init__(self, repository: ItemRepository) -> None:
        self.repository = repository

    def get_item(self, item_id: int) -> Item:
        item = self.repository.get(item_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found",
            )
        return item

    def list_items(self, skip: int = 0, limit: int = 100) -> PaginatedResponse:
        items = self.repository.list(skip=skip, limit=limit)
        total = self.repository.count()
        return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)

    def create_item(self, data: ItemCreate) -> Item:
        return self.repository.create(data.model_dump())

    def update_item(self, item_id: int, data: ItemUpdate) -> Item:
        item = self.get_item(item_id)
        return self.repository.update(item, data.model_dump(exclude_unset=True))

    def delete_item(self, item_id: int) -> None:
        item = self.get_item(item_id)
        self.repository.delete(item)
