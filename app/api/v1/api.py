from fastapi import APIRouter

from app.api.v1.endpoints import auth
from app.api.v1.endpoints import users
from app.api.v1.endpoints import items
from app.api.v1.endpoints import assignments
from app.api.v1.endpoints import documents


api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(items.router)
api_router.include_router(assignments.router)
api_router.include_router(documents.router)
