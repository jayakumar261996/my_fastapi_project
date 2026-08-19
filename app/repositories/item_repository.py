from sqlalchemy.orm import Session
from app.models.item import Item


class ItemRepository:
    """Data access layer for Item operations"""

    @staticmethod
    def create(db: Session, item: Item) -> Item:
        """Create a new item"""
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def get_by_id(db: Session, item_id: int) -> Item | None:
        """Get item by ID"""
        return db.query(Item).filter(Item.id == item_id).first()

    @staticmethod
    def get_by_name(db: Session, name: str) -> Item | None:
        """Get item by name"""
        return db.query(Item).filter(Item.name == name).first()

    @staticmethod
    def get_by_asset_tag(db: Session, asset_tag: str) -> Item | None:
        """Get item by asset tag"""
        return db.query(Item).filter(Item.asset_tag == asset_tag).first()

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        category: str | None = None,
        condition: str | None = None,
    ) -> tuple[list[Item], int]:
        """Get all items with optional filters, returns (items, total_count)"""
        query = db.query(Item)

        if category:
            query = query.filter(Item.category == category)

        if condition:
            query = query.filter(Item.condition == condition)

        total = query.count()
        items = query.offset(skip).limit(limit).all()

        return items, total

    @staticmethod
    def update(db: Session, item: Item, **kwargs) -> Item:
        """Update item fields"""
        for key, value in kwargs.items():
            if hasattr(item, key) and key not in ["id", "created_by_user_id", "created_at"]:
                setattr(item, key, value)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def delete(db: Session, item_id: int) -> bool:
        """Delete item"""
        item = db.query(Item).filter(Item.id == item_id).first()
        if item:
            db.delete(item)
            db.commit()
            return True
        return False

    @staticmethod
    def name_exists(db: Session, name: str, exclude_id: int | None = None) -> bool:
        """Check if item name exists"""
        query = db.query(Item).filter(Item.name == name)
        if exclude_id:
            query = query.filter(Item.id != exclude_id)
        return query.first() is not None

    @staticmethod
    def asset_tag_exists(db: Session, asset_tag: str, exclude_id: int | None = None) -> bool:
        """Check if asset tag exists"""
        query = db.query(Item).filter(Item.asset_tag == asset_tag)
        if exclude_id:
            query = query.filter(Item.id != exclude_id)
        return query.first() is not None

    @staticmethod
    def get_count(db: Session) -> int:
        """Get total count of items"""
        return db.query(Item).count()
