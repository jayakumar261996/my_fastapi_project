from sqlalchemy import select, and_
from sqlalchemy.orm import Session, selectinload

from app.models import Document
from app.schemas.document import DocumentCreate, DocumentUpdate


class DocumentRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_document(self, document_data: DocumentCreate, owner_id: int, created_by_user_id: int) -> Document:
        """Create a new document"""
        document = Document(
            file_name=document_data.file_name,
            file_type=document_data.file_type,
            file_size=document_data.file_size,
            cloudinary_url=document_data.cloudinary_url,
            cloudinary_public_id=document_data.cloudinary_public_id,
            document_category=document_data.document_category,
            description=document_data.description,
            owner_id=owner_id,
            created_by_user_id=created_by_user_id,
            related_item_id=document_data.related_item_id,
            related_assignment_id=document_data.related_assignment_id,
        )
        self.session.add(document)
        self.session.flush()
        return document

    def get_document_by_id(self, document_id: int) -> Document | None:
        """Get document by ID with relationships"""
        query = (
            select(Document)
            .where(Document.id == document_id)
            .options(
                selectinload(Document.owner),
                selectinload(Document.created_by_user),
            )
        )
        result = self.session.execute(query)
        return result.scalar_one_or_none()

    def get_user_documents(self, user_id: int, category: str | None = None, status: str = "active") -> list[Document]:
        """Get all documents owned by a user"""
        query = select(Document).where(
            and_(
                Document.owner_id == user_id,
                Document.status == status,
            )
        )

        if category:
            query = query.where(Document.document_category == category)

        query = query.options(
            selectinload(Document.owner),
            selectinload(Document.created_by_user),
        ).order_by(Document.created_at.desc())

        result = self.session.execute(query)
        return result.scalars().all()

    def get_item_documents(self, item_id: int, status: str = "active") -> list[Document]:
        """Get all documents related to an item"""
        query = select(Document).where(
            and_(
                Document.related_item_id == item_id,
                Document.status == status,
            )
        ).options(
            selectinload(Document.owner),
            selectinload(Document.created_by_user),
        ).order_by(Document.created_at.desc())

        result = self.session.execute(query)
        return result.scalars().all()

    def get_assignment_documents(self, assignment_id: int, status: str = "active") -> list[Document]:
        """Get all documents related to an assignment"""
        query = select(Document).where(
            and_(
                Document.related_assignment_id == assignment_id,
                Document.status == status,
            )
        ).options(
            selectinload(Document.owner),
            selectinload(Document.created_by_user),
        ).order_by(Document.created_at.desc())

        result = self.session.execute(query)
        return result.scalars().all()

    def get_category_documents(self, category: str, status: str = "active") -> list[Document]:
        """Get all documents by category"""
        query = select(Document).where(
            and_(
                Document.document_category == category,
                Document.status == status,
            )
        ).options(
            selectinload(Document.owner),
            selectinload(Document.created_by_user),
        ).order_by(Document.created_at.desc())

        result = self.session.execute(query)
        return result.scalars().all()

    def update_document(self, document_id: int, update_data: DocumentUpdate) -> Document | None:
        """Update document details"""
        document = self.get_document_by_id(document_id)
        if not document:
            return None

        if update_data.description is not None:
            document.description = update_data.description
        if update_data.document_category is not None:
            document.document_category = update_data.document_category
        if update_data.status is not None:
            document.status = update_data.status

        self.session.flush()
        return document

    def delete_document(self, document_id: int) -> bool:
        """Delete document"""
        document = self.get_document_by_id(document_id)
        if not document:
            return False

        self.session.delete(document)
        self.session.flush()
        return True

    def get_user_profile_image(self, user_id: int) -> Document | None:
        """Get user's profile image"""
        query = select(Document).where(
            and_(
                Document.owner_id == user_id,
                Document.document_category == "profile_image",
                Document.status == "active",
            )
        ).options(
            selectinload(Document.owner),
            selectinload(Document.created_by_user),
        ).order_by(Document.created_at.desc()).limit(1)

        result = self.session.execute(query)
        return result.scalar_one_or_none()

    def get_all_user_profile_images(self) -> list[Document]:
        """Get all active profile images (admin only)"""
        query = select(Document).where(
            and_(
                Document.document_category == "profile_image",
                Document.status == "active",
            )
        ).options(
            selectinload(Document.owner),
            selectinload(Document.created_by_user),
        ).order_by(Document.created_at.desc())

        result = self.session.execute(query)
        return result.scalars().all()
