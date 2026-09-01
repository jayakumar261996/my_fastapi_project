import cloudinary
import cloudinary.uploader
import cloudinary.api
from app.core.config import settings


def init_cloudinary():
    """Initialize Cloudinary with environment variables"""
    cloudinary.config(
        cloud_name=settings.CLOUDINARY_CLOUD_NAME,
        api_key=settings.CLOUDINARY_API_KEY,
        api_secret=settings.CLOUDINARY_API_SECRET,
    )


def upload_file_to_cloudinary(file, folder: str = "documents"):
    """
    Upload a file to Cloudinary

    Args:
        file: File object from FastAPI
        folder: Cloudinary folder path

    Returns:
        dict with public_id, secure_url, resource_type, size
    """
    try:
        result = cloudinary.uploader.upload(
            file.file,
            folder=f"fastapi_app/{folder}",
            resource_type="auto",
        )
        return {
            "public_id": result.get("public_id"),
            "url": result.get("secure_url"),
            "resource_type": result.get("resource_type"),
            "size": result.get("bytes"),
            "format": result.get("format"),
        }
    except Exception as e:
        raise Exception(f"Cloudinary upload failed: {str(e)}")


def delete_file_from_cloudinary(public_id: str):
    """
    Delete a file from Cloudinary

    Args:
        public_id: Cloudinary public ID of the file

    Returns:
        Result from Cloudinary API
    """
    try:
        result = cloudinary.uploader.destroy(public_id, resource_type="auto")
        return result
    except Exception as e:
        raise Exception(f"Cloudinary deletion failed: {str(e)}")
