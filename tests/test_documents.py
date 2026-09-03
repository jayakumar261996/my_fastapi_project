from datetime import datetime
import pytest

from app.db.database import SessionLocal, Base, engine
from app.models.user import User
from app.models.document import Document
from app.schemas.document import DocumentResponse, DocumentListResponse, DocumentUploadResponse, DocumentCreate
from app.services.document_service import DocumentService


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        db.query(Document).delete()
        db.query(User).delete()
        db.commit()
        yield db
    finally:
        db.close()


def test_document_response_model_validate_from_orm(db_session):
    user = User(
        username="doc_test_user",
        email="doc_test_user@example.com",
        hashed_password="secret_password",
        role="user",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    doc = Document(
        file_name="test_policy.pdf",
        file_type="pdf",
        file_size=1024,
        cloudinary_url="https://res.cloudinary.com/demo/image/upload/sample.pdf",
        cloudinary_public_id="sample_pdf_id",
        document_category="policy_document",
        description="A test policy document",
        owner_id=user.id,
        created_by_user_id=user.id,
        status="active",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    # Validate DocumentResponse from ORM model
    response = DocumentResponse.model_validate(doc)
    assert response.id == doc.id
    assert response.file_name == "test_policy.pdf"
    assert response.file_size == 1024
    assert response.cloudinary_public_id == "sample_pdf_id"
    assert response.document_category == "policy_document"

    # Validate DocumentListResponse from ORM model
    list_response = DocumentListResponse.model_validate(doc)
    assert list_response.id == doc.id
    assert list_response.file_name == "test_policy.pdf"

    # Validate DocumentUploadResponse from ORM model
    upload_response = DocumentUploadResponse.model_validate(doc)
    assert upload_response.file_name == "test_policy.pdf"
    assert upload_response.cloudinary_public_id == "sample_pdf_id"


def test_document_service_get_document(db_session):
    user = User(
        username="doc_owner_user",
        email="doc_owner_user@example.com",
        hashed_password="secret_password",
        role="user",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    service = DocumentService(db_session)
    doc_create = DocumentCreate(
        file_name="receipt.png",
        file_type="png",
        file_size=2048,
        cloudinary_url="https://res.cloudinary.com/demo/image/upload/receipt.png",
        cloudinary_public_id="receipt_id_123",
        document_category="receipt",
        description="Office supplies",
    )
    created_doc = service.repository.create_document(
        doc_create,
        owner_id=user.id,
        created_by_user_id=user.id,
    )
    db_session.commit()

    # Call get_document and ensure DocumentResponse.model_validate succeeds
    doc_response = service.get_document(created_doc.id)
    assert isinstance(doc_response, DocumentResponse)
    assert doc_response.file_name == "receipt.png"
    assert doc_response.owner.id == user.id

    # Call get_user_documents (sync)
    user_docs = service.get_user_documents(
        user_id=user.id,
        current_user_id=user.id,
        current_user_role=user.role,
    )
    assert len(user_docs) == 1
    assert isinstance(user_docs[0], DocumentListResponse)
    assert user_docs[0].file_name == "receipt.png"
