from sqlalchemy.orm import Session

from app.features.items.models import Item
from app.infrastructure.repositories.base import BaseRepository


class ItemRepository(BaseRepository[Item]):
    def __init__(self, db: Session) -> None:
        super().__init__(model=Item, db=db)

    def get_by_title(self, title: str) -> Item | None:
        return self.db.query(Item).filter(Item.title == title).first()
