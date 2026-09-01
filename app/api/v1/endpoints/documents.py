from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.security import get_current_user
from app.services.document_service import DocumentService
from app.schemas.document import (
    DocumentResponse,
    DocumentListResponse,
    DocumentUploadResponse,
    DocumentUpdate,
)
from app.models import User

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentUploadResponse)
def upload_document(
    file: UploadFile = File(...),
    document_category: str = Query(
        ...,
        description="Document category",
        pattern="^(profile_image|policy_document|maintenance_record|warranty|receipt|other)$"
    ),
    description: str | None = Query(None),
    related_item_id: int | None = Query(None),
    related_assignment_id: int | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Upload a document/image to Cloudinary

    Supported file types:
    - Images: PNG, JPEG, GIF, WebP
    - Documents: PDF, DOC, DOCX, XLS, XLSX

    Document categories:
    - profile_image: User profile pictures
    - policy_document: Store/company policy documents
    - maintenance_record: Item maintenance records
    - warranty: Item warranty documents
    - receipt: Purchase receipts
    - other: Other documents
    """
    service = DocumentService(db)
    result = service.upload_document(
        file=file,
        user_id=current_user.id,
        document_category=document_category,
        description=description,
        related_item_id=related_item_id,
        related_assignment_id=related_assignment_id,
    )
    return {
        "file_name": result.file_name,
        "file_type": result.file_type,
        "file_size": result.file_size,
        "cloudinary_url": result.cloudinary_url,
        "cloudinary_public_id": result.cloudinary_public_id,
        "message": "Document uploaded successfully"
    }


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific document"""
    service = DocumentService(db)
    return service.get_document(document_id)


@router.get("/me/documents", response_model=list[DocumentListResponse])
def get_user_documents(
    category: str | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get all documents for the current user

    - Users can view their own documents
    - Admins can view any user's documents by specifying user_id in query parameter
    """
    service = DocumentService(db)
    return service.get_user_documents(
        user_id=current_user.id,
        current_user_id=current_user.id,
        current_user_role=current_user.role,
        category=category,
    )


@router.get("/me/profile-image", response_model=DocumentListResponse | None)
def get_user_profile_image(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the current user's profile image"""
    service = DocumentService(db)
    return service.get_user_profile_image(current_user.id)


@router.get("/admin/profile-images", response_model=list[DocumentListResponse])
def get_all_profile_images(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get all user profile images (admin only)
    """
    service = DocumentService(db)
    return service.get_all_profile_images(current_user.role)


@router.get("/item/{item_id}/documents", response_model=list[DocumentListResponse])
def get_item_documents(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all documents related to an item"""
    service = DocumentService(db)
    return service.get_item_documents(item_id)


@router.get("/assignment/{assignment_id}/documents", response_model=list[DocumentListResponse])
def get_assignment_documents(
    assignment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all documents related to an assignment"""
    service = DocumentService(db)
    return service.get_assignment_documents(assignment_id)


@router.get("/category/{category}/documents", response_model=list[DocumentListResponse])
def get_category_documents(
    category: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all documents in a specific category"""
    service = DocumentService(db)
    return service.get_category_documents(category)


@router.patch("/{document_id}", response_model=DocumentResponse)
def update_document(
    document_id: int,
    update_data: DocumentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update document details

    - Users can only update their own documents
    - Admins can update any document
    """
    service = DocumentService(db)
    return service.update_document(
        document_id=document_id,
        update_data=update_data,
        current_user_id=current_user.id,
        current_user_role=current_user.role,
    )


@router.delete("/{document_id}", response_model=dict)
def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Delete a document

    - Users can only delete their own documents
    - Admins can delete any document
    - Document will be removed from Cloudinary and database
    """
    service = DocumentService(db)
    return service.delete_document(
        document_id=document_id,
        current_user_id=current_user.id,
        current_user_role=current_user.role,
    )
