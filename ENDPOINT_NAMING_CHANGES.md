# FastAPI Project with JWT Authentication

A modern, production-ready FastAPI application with JWT authentication, SQLAlchemy ORM, and clean architecture.

## Project Overview

This is a professional FastAPI project template designed with best practices, scalability, and security in mind. It includes:

- ✅ JWT-based authentication and authorization
- ✅ SQLAlchemy ORM with async database support
- ✅ Pydantic validation for requests/responses
- ✅ Role-based access control (RBAC)
- ✅ Clean separation of concerns
- ✅ Production-ready error handling

## Project Structure

```
my_fastapi_project/                  # Project root directory
├── app/                              # Main application package
│   ├── __init__.py                   # Marks app as a Python package
│   ├── main.py                       # Creates and configures the FastAPI application
│   ├── api/                          # API routing package
│   │   ├── __init__.py               # Marks api as a Python package
│   │   └── v1/                       # Version 1 API package
│   │       ├── __init__.py           # Marks v1 as a Python package
│   │       ├── api.py                # Registers all version 1 routers
│   │       └── endpoints/             # HTTP endpoint implementations
│   │           ├── __init__.py       # Marks endpoints as a Python package
│   │           ├── auth.py           # Signup, login, and current-user routes
│   │           ├── users.py          # User profile and administration routes
│   │           ├── items.py          # Inventory item routes
│   │           └── assignments.py    # Item assignment and action routes
│   ├── core/                          # Shared application configuration and utilities
│   │   ├── __init__.py               # Marks core as a Python package
│   │   ├── config.py                 # Loads application settings and environment values
│   │   ├── enums.py                  # Defines shared enumerations and constants
│   │   ├── exceptions.py             # Defines application-specific exceptions
│   │   └── security.py               # Password hashing, JWT, and authorization helpers
│   ├── db/                            # Database connection and session package
│   │   ├── __init__.py               # Marks db as a Python package
│   │   └── database.py               # Configures SQLAlchemy engine, sessions, and base model
│   ├── models/                        # SQLAlchemy database entity definitions
│   │   ├── __init__.py               # Exposes database models as a package
│   │   ├── user.py                   # User database model
│   │   ├── item.py                   # Inventory item database model
│   │   └── assignment.py             # Item assignment database model
│   ├── repositories/                  # Data access layer for database operations
│   │   ├── __init__.py               # Marks repositories as a Python package
│   │   ├── user_repository.py        # User queries and persistence operations
│   │   ├── item_repository.py        # Inventory item queries and persistence operations
│   │   └── assignment_repository.py  # Assignment queries and persistence operations
│   ├── schemas/                       # Pydantic request and response definitions
│   │   ├── __init__.py               # Marks schemas as a Python package
│   │   ├── user.py                   # User request and response schemas
│   │   ├── item.py                   # Item request and response schemas
│   │   ├── assignment.py             # Assignment request and response schemas
│   │   └── token.py                  # Authentication token schemas
│   └── services/                      # Business logic layer
│       ├── __init__.py               # Marks services as a Python package
│       ├── user_service.py           # User management and authorization rules
│       ├── item_service.py           # Inventory business operations
│       └── assignment_service.py     # Assignment lifecycle and action rules
├── scripts/                          # Local database and API verification utilities
│   ├── manual_api_smoke_test.py      # Runs API flow checks against a live server
│   ├── db_bootstrap_check.py         # Creates the schema and verifies a database write
│   ├── reset_database.py              # Drops and recreates the database schema
│   └── check_users_schema.py         # Inspects and prints users table columns
├── tests/                            # Automated test suite
│   └── test_roles.py                 # Tests role-based access behavior
├── requirements.txt                  # Declares Python package dependencies
├── .gitignore                        # Lists files excluded from version control
├── README.md                         # Main project documentation
└── app.db                            # Local SQLite database generated at runtime
```

## Useful helper scripts

These scripts are for local debugging and verification. They are not part of the application runtime and should not be confused with the real pytest tests.

### 1) Manual API smoke test

File: [scripts/manual_api_smoke_test.py](scripts/manual_api_smoke_test.py)

Purpose:

- Sends a full set of requests to a running FastAPI app
- Exercises signup, login, profile access, item creation, assignment flow, and damage reporting
- Prints the response status and JSON payload for each step

Run it from the project root when the server is already running:

```bash
venv\Scripts\python.exe scripts\manual_api_smoke_test.py
```

On Linux/macOS:

```bash
python scripts/manual_api_smoke_test.py
```

> This script expects the app to be running at http://localhost:8000.

### 2) Database bootstrap check

File: [scripts/db_bootstrap_check.py](scripts/db_bootstrap_check.py)

Purpose:

- Creates all SQLAlchemy tables
- Attempts to insert a sample superadmin user
- Confirms the application can write to the database

Run it:

```bash
venv\Scripts\python.exe scripts\db_bootstrap_check.py
```

On Linux/macOS:

```bash
python scripts/db_bootstrap_check.py
```

### 3) Reset database

File: [scripts/reset_database.py](scripts/reset_database.py)

Purpose:

- Drops all tables
- Re-creates the database schema
- Prints the schema for users, items, and item assignments

Run it when you want a fresh database:

```bash
venv\Scripts\python.exe scripts\reset_database.py
```

On Linux/macOS:

```bash
python scripts/reset_database.py
```

### 4) Check users table schema

File: [scripts/check_users_schema.py](scripts/check_users_schema.py)

Purpose:

- Opens the SQLite database
- Reads the users table columns
- Prints each column name and SQL type

Run it:

```bash
venv\Scripts\python.exe scripts\check_users_schema.py
```

On Linux/macOS:

```bash
python scripts/check_users_schema.py
```

## Getting Started

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Virtual environment recommended

### Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd my_fastapi_project
   ```

2. **Create a virtual environment**

   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

5. **Create `.env` file** (in project root)
   ```env
   DATABASE_URL=sqlite:///./test.db
   SECRET_KEY=your-secret-key-change-this-in-production
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

## Running the Application

### Development Server

```bash
uvicorn app.main:app --reload
```

API available at: `http://localhost:8000`

### API Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Production Server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## API Endpoints

### Authentication Endpoints

| Method | Endpoint                | Description             | Auth Required |
| ------ | ----------------------- | ----------------------- | ------------- |
| `POST` | `/api/v1/auth/register` | Register a new user     | ❌ No         |
| `POST` | `/api/v1/auth/login`    | Login and get JWT token | ❌ No         |

### User Endpoints

| Method | Endpoint           | Description              | Auth Required | Role  |
| ------ | ------------------ | ------------------------ | ------------- | ----- |
| `GET`  | `/api/v1/users/me` | Get current user profile | ✅ Yes        | Any   |
| `GET`  | `/api/v1/users/`   | Get all users            | ✅ Yes        | admin |

### Root Endpoint

| Method | Endpoint | Description  |
| ------ | -------- | ------------ |
| `GET`  | `/`      | Health check |

## Usage Examples

### 1. Register a New User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

**Response:**

```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "role": "user",
  "is_active": true
}
```

### 2. Login and Get Token

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john_doe&password=securepassword123"
```

**Response:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Get Current User Profile

```bash
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

**Response:**

```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "role": "user",
  "is_active": true
}
```

## Project Directories Explanation

### `/app/api/v1/endpoints/`

API route handlers for different resources.

**Files:**

- `auth.py` - User registration and login
- `users.py` - User profile and user management

### `/app/models/`

SQLAlchemy ORM models representing database tables.

**Current Models:**

- `User` - User model with fields: `id`, `username`, `email`, `hashed_password`, `role`, `is_active`

### `/app/schemas/`

Pydantic models for request/response validation.

**Current Schemas:**

- `UserCreate` - For registration requests
- `UserResponse` - For API responses
- `TokenResponse` - For login responses

### `/app/core/`

Configuration and security utilities.

**Files:**

- `config.py` - Settings loaded from environment variables
- `security.py` - JWT token creation, password hashing, and user dependency injection

### `/app/db/`

Database configuration and session management.

**Files:**

- `database.py` - SQLAlchemy engine, SessionLocal, Base class, and `get_db()` dependency

### `/app/services/`

Business logic layer (currently empty, ready for expansion).

## Dependencies Included

| Package           | Version | Purpose                          |
| ----------------- | ------- | -------------------------------- |
| fastapi           | 0.104.1 | Web framework                    |
| uvicorn           | 0.24.0  | ASGI server                      |
| pydantic          | 2.5.0   | Data validation                  |
| pydantic-settings | 2.1.0   | Settings management              |
| sqlalchemy        | 2.0.23  | ORM for database                 |
| python-dotenv     | 1.0.0   | Environment variables            |
| python-jose       | 3.3.0   | JWT authentication               |
| passlib           | 1.7.4   | Password hashing                 |
| email-validator   | >=2.1.0 | Email validation                 |
| dnspython         | >=2.0.0 | DNS lookups for email validation |
| pytest            | 7.4.3   | Testing framework                |
| pytest-asyncio    | 0.21.1  | Async test support               |

## Development Workflow

### Creating a New Endpoint

1. Create a new file in `app/api/v1/endpoints/` (e.g., `products.py`)
2. Define your router with proper dependency injection:

   ```python
   from fastapi import APIRouter, Depends
   from sqlalchemy.orm import Session
   from app.db.database import get_db
   from app.core.security import get_current_user
   from app.models.user import User

   router = APIRouter(
       prefix="/products",
       tags=["products"]
   )

   @router.get("/")
   async def get_products(
       current_user: User = Depends(get_current_user),
       db: Session = Depends(get_db)
   ):
       # Your logic here
       return {"products": []}
   ```

3. Include the router in `app/api/v1/api.py`:
   ```python
   from app.api.v1.endpoints import products
   api_router.include_router(products.router)
   ```

### Creating a New Database Model

1. Create the model in `app/models/user_model.py`:

   ```python
   from sqlalchemy.orm import Mapped, mapped_column
   from app.db.database import Base

   class Product(Base):
       __tablename__ = "products"
       id: Mapped[int] = mapped_column(primary_key=True)
       name: Mapped[str]
       price: Mapped[float]
   ```

2. Create schemas in `app/schemas/product.py`:

   ```python
   from pydantic import BaseModel

   class ProductResponse(BaseModel):
       id: int
       name: str
       price: float
   ```

3. Create endpoints and use the model with your schemas

### Running Tests

```bash
pytest
```

With coverage:

```bash
pytest --cov=app
```

## Environment Variables

Create a `.env` file in the project root:

```env
DATABASE_URL=sqlite:///./test.db
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**Environment Variables Explanation:**

- `DATABASE_URL` - Database connection string (SQLite, PostgreSQL, MySQL, etc.)
- `SECRET_KEY` - Secret key for JWT signing (use a strong random string in production)
- `ALGORITHM` - JWT algorithm (HS256 is recommended)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - JWT token expiration time in minutes

## Common Tasks

### Changing the Database

1. Update `DATABASE_URL` in `.env`:

   ```env
   # PostgreSQL example
   DATABASE_URL=postgresql://user:password@localhost/dbname

   # MySQL example
   DATABASE_URL=mysql+pymysql://user:password@localhost/dbname
   ```

2. Install the appropriate database driver:
   ```bash
   pip install psycopg2-binary  # PostgreSQL
   pip install pymysql          # MySQL
   ```

### Adding Role-Based Access Control

The User model already includes a `role` field. Use it in endpoints:

```python
from app.core.security import require_role

@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    current_user: User = Depends(require_role("admin"))
):
    # Only admin users can access this
    pass
```

### Database Migrations with Alembic

```bash
# Initialize Alembic
pip install alembic
alembic init alembic

# Create a migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head
```

## Deployment

### Docker Deployment

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Create `.dockerignore`:

```
venv/
__pycache__/
*.pyc
.env
.git
.gitignore
```

Build and run:

```bash
docker build -t my-fastapi-app .
docker run -p 8000:8000 --env-file .env my-fastapi-app
```

### Environment Variables in Production

Use strong, unique values:

- Generate a secure `SECRET_KEY`:
  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(32))"
  ```
- Use a production database (PostgreSQL recommended)
- Set `ALGORITHM=HS256` (or HS512 for extra security)
- Adjust `ACCESS_TOKEN_EXPIRE_MINUTES` as needed

## Contributing

1. Create a new branch: `git checkout -b feature/your-feature`
2. Make your changes
3. Format code:
   ```bash
   pip install black isort
   black .
   isort .
   ```
4. Run tests: `pytest`
5. Commit: `git commit -m "Add your feature"`
6. Push: `git push origin feature/your-feature`
7. Create a Pull Request

## Security Best Practices

- ✅ Never commit `.env` file (add to `.gitignore`)
- ✅ Use HTTPS in production
- ✅ Implement CORS properly
- ✅ Validate all user inputs
- ✅ Use strong passwords and hashing (bcrypt)
- ✅ Rotate JWT secrets periodically
- ✅ Keep dependencies updated
- ✅ Use rate limiting for API endpoints
- ✅ Log security events

## Best Practices

- ✅ Use async/await for database and I/O operations
- ✅ Separate concerns: models, schemas, services, and endpoints
- ✅ Use dependency injection for database sessions
- ✅ Write tests for all business logic
- ✅ Document API endpoints with docstrings
- ✅ Use type hints for better code clarity
- ✅ Implement proper error handling and validation
- ✅ Use environment variables for configuration
- ✅ Keep dependencies updated

## Troubleshooting

### Port Already in Use

```bash
uvicorn app.main:app --reload --port 8001
```

### Module Not Found Errors

Ensure virtual environment is activated and dependencies are installed:

```bash
pip install -r requirements.txt
```

### Import Errors for email-validator

```bash
pip install email-validator
```

### Database Connection Issues

- Check your `DATABASE_URL` in `.env` file
- Ensure the database server is running
- Verify database credentials

### JWT Token Issues

- Ensure `SECRET_KEY` in `.env` is set correctly
- Check token expiration with `ACCESS_TOKEN_EXPIRE_MINUTES`
- Verify token format in Authorization header: `Bearer <token>`

### CORS Issues (if using frontend)

Add CORS middleware to `app/main.py`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
- [Python-Jose Documentation](https://python-jose.readthedocs.io/)
- [Passlib Documentation](https://passlib.readthedocs.io/)

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or suggestions, please create an issue in the repository.

---

**Happy coding! 🚀**

Made with ❤️ for FastAPI developers
