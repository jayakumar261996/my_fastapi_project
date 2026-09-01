from fastapi import FastAPI

from app.db.database import Base, engine
from app.models.user import User
from app.models.item import Item
from app.models.assignment import ItemAssignment
from app.models.document import Document
from app.core.cloudinary_config import init_cloudinary
from app.api.v1.api import api_router


Base.metadata.create_all(
    bind=engine
)

# Initialize Cloudinary
init_cloudinary()


app = FastAPI(
    title="User and Asset Management System",
    description="JWT-based API with role-based access control and item assignment management",
    version="1.0.0",
)


app.include_router(
    api_router,
    prefix="/api/v1",
)


@app.get("/")
def root():
    return {
        "message": "User and Asset Management System API is running",
        "version": "1.0.0",
    }
