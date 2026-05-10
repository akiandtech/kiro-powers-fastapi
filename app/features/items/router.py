from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.common.schemas.request import PaginationParams
from app.common.schemas.response import PaginatedResponse
from app.features.items.repository import ItemRepository
from app.features.items.schemas import ItemCreate, ItemResponse, ItemUpdate
from app.features.items.service import ItemService
from app.infrastructure.database.session import get_db

router = APIRouter(prefix="/items", tags=["items"])


def get_item_service(db: Session = Depends(get_db)) -> ItemService:
    return ItemService(repository=ItemRepository(db=db))


@router.get("/", response_model=PaginatedResponse[ItemResponse])
def list_items(
    pagination: PaginationParams = Depends(),
    service: ItemService = Depends(get_item_service),
):
    return service.list_items(skip=pagination.skip, limit=pagination.limit)


@router.get("/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, service: ItemService = Depends(get_item_service)):
    return service.get_item(item_id)


@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(data: ItemCreate, service: ItemService = Depends(get_item_service)):
    return service.create_item(data)


@router.patch("/{item_id}", response_model=ItemResponse)
def update_item(
    item_id: int,
    data: ItemUpdate,
    service: ItemService = Depends(get_item_service),
):
    return service.update_item(item_id, data)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, service: ItemService = Depends(get_item_service)):
    service.delete_item(item_id)
