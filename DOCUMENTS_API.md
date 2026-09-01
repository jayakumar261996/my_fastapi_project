# Document Management System - Complete Documentation

**Status**: ✅ Complete and Ready for Testing  
**Version**: 1.0.0  
**Last Updated**: September 1, 2026

---

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites & Setup](#prerequisites--setup)
3. [Core Components](#core-components)
4. [Database Schema](#database-schema)
5. [API Endpoints](#api-endpoints)
6. [Authorization Rules](#authorization-rules)
7. [Usage Workflows](#usage-workflows)
8. [Troubleshooting](#troubleshooting)

---

## Overview

The document management system enables users to upload, manage, and organize documents and images with Cloudinary integration. It supports:

✅ **File Storage** - All files stored in Cloudinary (PDF, images, Word docs, Excel sheets)  
✅ **User Profile Images** - Users upload pictures, admins see all  
✅ **Item Documentation** - Admins attach docs to items, users view  
✅ **Document Categories** - Policy documents, maintenance records, warranties, receipts  
✅ **Role-Based Access** - Admin vs regular user permissions  
✅ **Security** - JWT authentication, file validation, authorization checks

### Supported File Types

**Images**: PNG, JPEG, GIF, WebP  
**Documents**: PDF, DOC, DOCX, XLS, XLSX

### Document Categories

- `profile_image` - User profile pictures
- `policy_document` - Store/company policies
- `maintenance_record` - Item maintenance records
- `warranty` - Item warranty documents
- `receipt` - Purchase receipts
- `other` - Other documents

---

## Prerequisites & Setup

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This includes:

- `cloudinary>=1.40.0` - Cloud file storage
- `python-multipart>=0.0.6` - File upload handling

### Step 2: Create Cloudinary Account

1. Sign up (free) at https://cloudinary.com
2. Go to Dashboard → Settings → API Keys
3. Copy your credentials:
   - Cloud Name
   - API Key
   - API Secret

### Step 3: Configure Environment

Add to `.env` file:

```env
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

### Step 4: Run Application

```bash
uvicorn app.main:app --reload
```

Database tables are created automatically on first run.

---

## Core Components

### ✅ Document Model (`app/models/document.py`)

**Database Fields:**

```python
id: int                          # Primary key
file_name: str                   # Original filename
file_type: str                   # Extension (pdf, png, jpg, etc.)
file_size: int                   # File size in bytes
cloudinary_url: str              # CDN URL for access
cloudinary_public_id: str        # Cloudinary identifier
document_category: str           # Category type
description: str                 # Optional description
owner_id: int                    # User who owns document
created_by_user_id: int          # User who uploaded
related_item_id: int (optional)  # Links to Item
related_assignment_id: int       # Links to Assignment
status: str                      # active, archived, deleted
created_at: datetime             # Creation timestamp
updated_at: datetime             # Last update timestamp
```

**Relationships:**

- Document → User (owner)
- Document → Item (optional)
- Document → ItemAssignment (optional)

### ✅ Updated Models

**User Model** (`app/models/user.py`)

- Added `profile_image_url: str` field
- Added `documents: list[Document]` relationship

**Item Model** (`app/models/item.py`)

- Added `documents: list[Document]` relationship

**ItemAssignment Model** (`app/models/assignment.py`)

- Added `documents: list[Document]` relationship

### ✅ Schemas

**DocumentCreate** - For creating documents

```python
file_name: str
file_type: str
file_size: int
cloudinary_url: str
cloudinary_public_id: str
document_category: str
description: str (optional)
related_item_id: int (optional)
related_assignment_id: int (optional)
```

**DocumentUpdate** - For partial updates

```python
description: str (optional)
document_category: str (optional)
status: str (optional)
```

**DocumentResponse** - Full document with relationships  
**DocumentListResponse** - Lightweight list format  
**DocumentUploadResponse** - Upload confirmation

### ✅ Repository Layer (`app/repositories/document_repository.py`)

Methods available:

- `create_document()` - Create new document
- `get_document_by_id()` - Get with relationships
- `get_user_documents()` - Get user's documents with filtering
- `get_item_documents()` - Get item's documents
- `get_assignment_documents()` - Get assignment's documents
- `get_category_documents()` - Get by category
- `update_document()` - Update metadata
- `delete_document()` - Remove document
- `get_user_profile_image()` - Get user's current profile
- `get_all_user_profile_images()` - Get all profiles (admin)

### ✅ Service Layer (`app/services/document_service.py`)

Handles:

- File type validation
- Cloudinary upload/delete orchestration
- Authorization checks
- Role-based access control
- Document lifecycle management

### ✅ API Router (`app/api/v1/endpoints/documents.py`)

10 endpoints with full documentation and authorization

### ✅ Cloudinary Config (`app/core/cloudinary_config.py`)

Functions:

- `init_cloudinary()` - Initialize with credentials
- `upload_file_to_cloudinary()` - Async upload
- `delete_file_from_cloudinary()` - Async delete

---

## Database Schema

```sql
CREATE TABLE documents (
  id INTEGER PRIMARY KEY,
  file_name VARCHAR(255) NOT NULL,
  file_type VARCHAR(50) NOT NULL,
  file_size BIGINT NOT NULL,
  cloudinary_url TEXT NOT NULL,
  cloudinary_public_id VARCHAR(255) UNIQUE NOT NULL,
  document_category VARCHAR(50) NOT NULL,
  description TEXT,
  owner_id INTEGER NOT NULL,
  created_by_user_id INTEGER NOT NULL,
  related_item_id INTEGER,
  related_assignment_id INTEGER,
  status VARCHAR(20) DEFAULT 'active',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,

  FOREIGN KEY (owner_id) REFERENCES users(id),
  FOREIGN KEY (created_by_user_id) REFERENCES users(id),
  FOREIGN KEY (related_item_id) REFERENCES items(id),
  FOREIGN KEY (related_assignment_id) REFERENCES item_assignments(id),

  INDEX idx_owner_id (owner_id),
  INDEX idx_category (document_category),
  INDEX idx_status (status),
  INDEX idx_created_at (created_at)
);
```

---

## API Endpoints

### Base URL

```
http://localhost:8000/api/v1
```

### Authentication

All endpoints (except public profile image) require JWT token:

```bash
Authorization: Bearer YOUR_ACCESS_TOKEN
```

### Upload Endpoints

#### Upload Document

**POST** `/documents/upload`

Upload document/image to Cloudinary

**Query Parameters:**

- `document_category` (required) - One of the 6 categories
- `description` (optional) - Document description
- `related_item_id` (optional) - Link to item
- `related_assignment_id` (optional) - Link to assignment

**Example:**

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer TOKEN" \
  -F "file=@profile.png" \
  -F "document_category=profile_image" \
  -F "description=My profile picture"
```

**Response (200):**

```json
{
  "file_name": "profile.png",
  "file_type": "png",
  "file_size": 102400,
  "cloudinary_url": "https://res.cloudinary.com/.../profile.png",
  "cloudinary_public_id": "fastapi_app/profile_image/xyz",
  "message": "Document uploaded successfully"
}
```

---

### Retrieval Endpoints

#### Get Specific Document

**GET** `/documents/{document_id}`

Get details of a specific document

**Example:**

```bash
curl -X GET "http://localhost:8000/api/v1/documents/1" \
  -H "Authorization: Bearer TOKEN"
```

---

#### Get User's Documents

**GET** `/documents/user/{user_id}/documents`

Get all documents for a user

**Query Parameters:**

- `category` (optional) - Filter by document category

**Authorization:**

- Users can only see their own documents
- Admins can see any user's documents

**Example:**

```bash
curl -X GET "http://localhost:8000/api/v1/documents/user/1/documents?category=profile_image" \
  -H "Authorization: Bearer TOKEN"
```

---

#### Get User's Profile Image (Public)

**GET** `/documents/user/{user_id}/profile-image`

Get user's current profile image - **No authentication required**

**Example:**

```bash
curl -X GET "http://localhost:8000/api/v1/documents/user/1/profile-image"
```

---

#### Get All Profile Images (Admin Only)

**GET** `/documents/admin/profile-images`

Admin endpoint to see all user profile images

**Authorization:** Admin token required

**Example:**

```bash
curl -X GET "http://localhost:8000/api/v1/documents/admin/profile-images" \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

---

#### Get Item Documents

**GET** `/documents/item/{item_id}/documents`

Get all documents related to a specific item

**Example:**

```bash
curl -X GET "http://localhost:8000/api/v1/documents/item/5/documents" \
  -H "Authorization: Bearer TOKEN"
```

---

#### Get Assignment Documents

**GET** `/documents/assignment/{assignment_id}/documents`

Get all documents related to a specific assignment

**Example:**

```bash
curl -X GET "http://localhost:8000/api/v1/documents/assignment/2/documents" \
  -H "Authorization: Bearer TOKEN"
```

---

#### Get Documents by Category

**GET** `/documents/category/{category}/documents`

Get all documents in a specific category

**Example:**

```bash
curl -X GET "http://localhost:8000/api/v1/documents/category/policy_document/documents" \
  -H "Authorization: Bearer TOKEN"
```

---

### Update Endpoints

#### Update Document

**PATCH** `/documents/{document_id}`

Update document description, category, or status

**Request Body:**

```json
{
  "description": "Updated description",
  "document_category": "maintenance_record",
  "status": "archived"
}
```

**Authorization:**

- Users can only update their own documents
- Admins can update any document

**Example:**

```bash
curl -X PATCH "http://localhost:8000/api/v1/documents/1" \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"description": "Updated description"}'
```

---

### Delete Endpoints

#### Delete Document

**DELETE** `/documents/{document_id}`

Delete document (removes from Cloudinary and database)

**Authorization:**

- Users can only delete their own documents
- Admins can delete any document

**Example:**

```bash
curl -X DELETE "http://localhost:8000/api/v1/documents/1" \
  -H "Authorization: Bearer TOKEN"
```

**Response (200):**

```json
{
  "message": "Document deleted successfully"
}
```

---

## Authorization Rules

### Profile Images

- **Upload**: Only user can upload their own
- **View Own**: User can view their own
- **View All**: Only admin can see all user images
- **Public View**: Anyone can see specific user's profile image
- **Delete**: Only owner or admin

### Item Documents

- **Upload**: Only admin can upload for items
- **View**: All authenticated users can view
- **Update**: Only owner/admin
- **Delete**: Only owner/admin

### User-Owned Documents

- **View**: Owner can see own, admin can see any
- **Update**: Owner can update own, admin can update any
- **Delete**: Owner can delete own, admin can delete any

### Admin-Only Endpoints

- `GET /documents/admin/profile-images` - View all user images

---

## Usage Workflows

### Workflow 1: User Uploads Profile Image

**Step 1:** Login and get token

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "john_doe", "password": "password123"}'
```

**Step 2:** Upload profile image

```bash
TOKEN=$(previous_response.access_token)
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@profile.jpg" \
  -F "document_category=profile_image" \
  -F "description=My profile picture"
```

**Step 3:** Verify public access

```bash
curl -X GET "http://localhost:8000/api/v1/documents/user/1/profile-image"
```

**Step 4:** Admin views all profile images

```bash
curl -X GET "http://localhost:8000/api/v1/documents/admin/profile-images" \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

---

### Workflow 2: Admin Manages Item Documentation

**Step 1:** Admin uploads maintenance record for item

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -F "file=@maintenance_record.pdf" \
  -F "document_category=maintenance_record" \
  -F "description=Annual preventive maintenance performed on 2024-01-15" \
  -F "related_item_id=5"
```

**Step 2:** Admin uploads warranty document

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -F "file=@warranty.pdf" \
  -F "document_category=warranty" \
  -F "related_item_id=5"
```

**Step 3:** View all item documents

```bash
curl -X GET "http://localhost:8000/api/v1/documents/item/5/documents" \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

**Step 4:** User views assigned item documentation

```bash
curl -X GET "http://localhost:8000/api/v1/documents/item/5/documents" \
  -H "Authorization: Bearer USER_TOKEN"
```

---

### Workflow 3: Upload and Update Document

**Step 1:** Upload policy document

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -F "file=@policy.pdf" \
  -F "document_category=policy_document" \
  -F "description=Company policies"
```

**Step 2:** Update document description

```bash
curl -X PATCH "http://localhost:8000/api/v1/documents/1" \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"description": "Updated company policies 2024"}'
```

**Step 3:** Archive document

```bash
curl -X PATCH "http://localhost:8000/api/v1/documents/1" \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "archived"}'
```

**Step 4:** Delete document

```bash
curl -X DELETE "http://localhost:8000/api/v1/documents/1" \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

---

## Error Handling

### Common Error Responses

**401 Unauthorized**

```json
{
  "detail": "Not authenticated"
}
```

Solution: Provide valid access_token in Authorization header

---

**403 Forbidden**

```json
{
  "detail": "You can only view your own documents"
}
```

Solution: User trying to access another user's documents (non-admin)

---

**404 Not Found**

```json
{
  "detail": "Document not found"
}
```

Solution: Document ID doesn't exist

---

**400 Bad Request**

```json
{
  "detail": "File type image/bmp not allowed"
}
```

Solution: Use only supported file types

---

**500 Internal Server Error**

```json
{
  "detail": "Failed to upload file to Cloudinary: ..."
}
```

Solution: Check Cloudinary credentials and account status

---

## Troubleshooting

### Issue: Cloudinary upload fails

**Causes:**

- Incorrect credentials in .env
- Cloudinary account inactive
- Invalid API keys

**Solution:**

1. Verify .env file has correct credentials
2. Test credentials in Cloudinary dashboard
3. Regenerate API keys if needed

---

### Issue: File type not allowed

**Causes:**

- Unsupported file format
- Wrong MIME type

**Solution:**

- Use only: PNG, JPEG, GIF, WebP, PDF, DOC, DOCX, XLS, XLSX
- Check file extension matches content

---

### Issue: 403 Forbidden on admin endpoints

**Causes:**

- User doesn't have admin role
- Using user token instead of admin token

**Solution:**

- Verify user role is "admin" in database
- Use correct admin token
- Check token expiration

---

### Issue: Profile image not showing publicly

**Causes:**

- URL is incorrect
- Document status is not "active"

**Solution:**

- Verify cloudinary_url in database
- Check document status is "active"
- Verify user_id in request URL

---

## Files Created/Modified

### New Files Created

```
app/models/document.py
app/schemas/document.py
app/repositories/document_repository.py
app/services/document_service.py
app/api/v1/endpoints/documents.py
app/core/cloudinary_config.py
```

### Files Modified

```
requirements.txt                    # Added cloudinary, python-multipart
app/core/config.py                 # Added Cloudinary settings
app/models/user.py                 # Added profile_image_url, documents
app/models/item.py                 # Added documents relationship
app/models/assignment.py           # Added documents relationship
app/models/__init__.py             # Exported Document
app/schemas/user.py                # Added profile_image_url field
app/schemas/__init__.py            # Exported Document schemas
app/repositories/__init__.py       # Exported DocumentRepository
app/services/__init__.py           # Exported DocumentService
app/api/v1/endpoints/__init__.py  # Exported documents module
app/api/v1/api.py                 # Registered documents router
app/main.py                        # Initialize Cloudinary
.env                               # Added Cloudinary placeholders
```

---

## Testing

### Quick Test Commands

**Login:**

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "pass"}'
```

**Upload Test File:**

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer TOKEN" \
  -F "file=@test.png" \
  -F "document_category=other"
```

**List User Documents:**

```bash
curl -X GET "http://localhost:8000/api/v1/documents/user/1/documents" \
  -H "Authorization: Bearer TOKEN"
```

**Get Public Profile Image:**

```bash
curl -X GET "http://localhost:8000/api/v1/documents/user/1/profile-image" | jq '.'
```

---

## Summary

✅ **Complete Implementation**

- Document model with full relationships
- Cloudinary file storage integration
- 10 comprehensive API endpoints
- Role-based authorization
- File type validation
- Proper error handling
- Full documentation

✅ **Ready for Production**

- Secure JWT authentication
- Database relationships configured
- Async file operations
- Error handling and validation
- Comprehensive API documentation

**Next Steps:**

1. Configure Cloudinary credentials in `.env`
2. Install dependencies: `pip install -r requirements.txt`
3. Run application: `uvicorn app.main:app --reload`
4. Test endpoints using curl or Postman
5. Review error messages for troubleshooting

---

**Questions or Issues?** Refer to the appropriate section above or check Cloudinary dashboard logs.
