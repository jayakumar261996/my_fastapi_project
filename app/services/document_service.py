from fastapi import UploadFile, HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.document_repository import DocumentRepository
from app.core.cloudinary_config import upload_file_to_cloudinary, delete_file_from_cloudinary
from app.schemas.document import DocumentCreate, DocumentUpdate, DocumentResponse, DocumentListResponse
from app.models import Document, User


class DocumentService:
    def __init__(self, session: Session):
        self.session = session
        self.repository = DocumentRepository(session)

    def upload_document(
        self,
        file: UploadFile,
        user_id: int,
        document_category: str,
        description: str | None = None,
        related_item_id: int | None = None,
        related_assignment_id: int | None = None,
    ) -> DocumentResponse:
        """Upload a document to Cloudinary and save metadata"""

        # Validate file type
        allowed_types = {
            "image/png", "image/jpeg", "image/gif", "image/webp",
            "application/pdf", "application/msword",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/vnd.ms-excel",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        }

        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type {file.content_type} not allowed. Allowed types: {', '.join(allowed_types)}"
            )

        # Upload to Cloudinary
        try:
            cloudinary_data = upload_file_to_cloudinary(
                file, folder=document_category)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to upload file to Cloudinary: {str(e)}"
            )

        # Create document record
        document_create = DocumentCreate(
            file_name=file.filename,
            file_type=cloudinary_data.get("format", ""),
            file_size=cloudinary_data.get("size", 0),
            cloudinary_url=cloudinary_data.get("url", ""),
            cloudinary_public_id=cloudinary_data.get("public_id", ""),
            document_category=document_category,
            description=description,
            related_item_id=related_item_id,
            related_assignment_id=related_assignment_id,
        )

        document = self.repository.create_document(
            document_create,
            owner_id=user_id,
            created_by_user_id=user_id,
        )

        # Update user's profile_image_url if uploading a profile picture
        if document_category == "profile_image":
            user = self.session.query(User).filter(User.id == user_id).first()
            if user:
                user.profile_image_url = cloudinary_data.get("url", "")

        self.session.commit()

        # Fetch with relationships
        return self.get_document(document.id)

    def get_document(self, document_id: int) -> DocumentResponse:
        """Get document by ID"""
        document = self.repository.get_document_by_id(document_id)
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        return DocumentResponse.model_validate(document)

    def get_user_documents(
        self,
        user_id: int,
        current_user_id: int,
        current_user_role: str,
        category: str | None = None,
    ) -> list[DocumentListResponse]:
        """Get documents for a user"""

        # Users can only see their own documents unless they are admin
        if current_user_id != user_id and current_user_role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only view your own documents"
            )

        documents = self.repository.get_user_documents(
            user_id, category=category)
        return [DocumentListResponse.model_validate(doc) for doc in documents]

    def get_all_profile_images(self, current_user_role: str) -> list[DocumentListResponse]:
        """Get all user profile images (admin only)"""

        if current_user_role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can view all profile images"
            )

        documents = self.repository.get_all_user_profile_images()
        return [DocumentListResponse.model_validate(doc) for doc in documents]

    def get_user_profile_image(self, user_id: int) -> DocumentListResponse | None:
        """Get user's current profile image"""
        document = self.repository.get_user_profile_image(user_id)
        if document:
            return DocumentListResponse.model_validate(document)
        return None

    def get_item_documents(self, item_id: int) -> list[DocumentListResponse]:
        """Get all documents for an item"""
        documents = self.repository.get_item_documents(item_id)
        return [DocumentListResponse.model_validate(doc) for doc in documents]

    def get_assignment_documents(self, assignment_id: int) -> list[DocumentListResponse]:
        """Get all documents for an assignment"""
        documents = self.repository.get_assignment_documents(assignment_id)
        return [DocumentListResponse.model_validate(doc) for doc in documents]

    def get_category_documents(self, category: str) -> list[DocumentListResponse]:
        """Get all documents in a category"""
        documents = self.repository.get_category_documents(category)
        return [DocumentListResponse.model_validate(doc) for doc in documents]

    def update_document(
        self,
        document_id: int,
        update_data: DocumentUpdate,
        current_user_id: int,
        current_user_role: str,
    ) -> DocumentResponse:
        """Update document"""

        document = self.repository.get_document_by_id(document_id)
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        # Check authorization - owner or admin can update
        if document.owner_id != current_user_id and current_user_role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own documents"
            )

        updated = self.repository.update_document(document_id, update_data)
        self.session.commit()

        return self.get_document(document_id)

    def delete_document(
        self,
        document_id: int,
        current_user_id: int,
        current_user_role: str,
    ) -> dict:
        """Delete document and remove from Cloudinary"""

        document = self.repository.get_document_by_id(document_id)
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        # Check authorization
        if document.owner_id != current_user_id and current_user_role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only delete your own documents"
            )

        # Delete from Cloudinary
        try:
            delete_file_from_cloudinary(document.cloudinary_public_id)
        except Exception as e:
            # Log error but continue with database deletion
            print(f"Warning: Failed to delete from Cloudinary: {str(e)}")

        # Delete from database
        self.repository.delete_document(document_id)
        self.session.commit()

        return {"message": "Document deleted successfully"}
