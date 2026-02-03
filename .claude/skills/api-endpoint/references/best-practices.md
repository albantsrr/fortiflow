# FastAPI Best Practices for API Endpoints

Comprehensive guide to building production-quality FastAPI endpoints.

## Table of Contents

1. [Architecture Patterns](#architecture-patterns)
2. [Validation & Data Models](#validation--data-models)
3. [Error Handling](#error-handling)
4. [Authentication & Authorization](#authentication--authorization)
5. [Testing](#testing)
6. [Performance](#performance)
7. [Documentation](#documentation)
8. [Security](#security)

## Architecture Patterns

### Layered Architecture (Recommended)

Separate concerns into distinct layers:

```
Router (HTTP) → Service (Business Logic) → Repository (Data Access)
```

**Benefits:**
- Testable in isolation
- Reusable business logic
- Clear separation of concerns
- Easy to mock dependencies

**When to use:**
- Complex business logic
- Multiple data sources
- Need for unit testing
- Team collaboration

**Example structure:**
```python
# Router - Handle HTTP concerns
@router.post("/", response_model=UserResponse)
async def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    service = UserService(db)
    return service.create_user(data, current_user)

# Service - Business logic
class UserService:
    def create_user(self, data: UserCreate, actor: User) -> User:
        # Validate business rules
        if not self._can_create_user(actor):
            raise BusinessRuleViolation("User limit reached")

        # Use repository for data access
        repo = UserRepository(self.db)
        return repo.create(User(**data.model_dump(), created_by=actor.id))

# Repository - Data access
class UserRepository:
    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
```

### Simple Architecture (For Simple Endpoints)

For straightforward CRUD without complex logic:

```python
@router.post("/", response_model=TagResponse)
async def create_tag(
    data: TagCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Direct database access for simple operations
    tag = Tag(**data.model_dump(), user_id=current_user.id)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag
```

**When to use:**
- Simple CRUD operations
- No complex validation
- Single data source
- Prototyping

## Validation & Data Models

### Pydantic Schemas Best Practices

**1. Separate schemas for different operations:**

```python
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional
from datetime import datetime

# Base schema with common fields
class UserBase(BaseModel):
    """Shared fields across operations"""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, max_length=255)

# Creation schema - all required fields
class UserCreate(UserBase):
    """Schema for user registration"""
    password: str = Field(..., min_length=8, max_length=100)

    @field_validator('password')
    @classmethod
    def password_strength(cls, v: str) -> str:
        """Validate password meets security requirements"""
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain digit')
        return v

# Update schema - all fields optional
class UserUpdate(BaseModel):
    """Schema for updating user profile"""
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, max_length=255)

    model_config = ConfigDict(extra='forbid')  # Reject unknown fields

# Response schema - includes computed fields
class UserResponse(UserBase):
    """Schema for API responses"""
    id: int
    is_active: bool
    created_at: datetime
    subscription_tier: str

    # Exclude sensitive fields
    model_config = ConfigDict(
        from_attributes=True,  # Allow ORM model conversion
        json_schema_extra={
            "example": {
                "id": 1,
                "email": "user@example.com",
                "username": "johndoe",
                "full_name": "John Doe",
                "is_active": True,
                "created_at": "2024-01-01T00:00:00Z",
                "subscription_tier": "premium"
            }
        }
    )
```

**2. Use custom validators for business rules:**

```python
from pydantic import field_validator, model_validator

class RoutineCreate(BaseModel):
    name: str
    steps: List[RoutineStepCreate]

    @field_validator('name')
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip()

    @model_validator(mode='after')
    def validate_steps(self) -> 'RoutineCreate':
        """Cross-field validation"""
        if not self.steps:
            raise ValueError('Routine must have at least one step')
        if len(self.steps) > 50:
            raise ValueError('Routine cannot have more than 50 steps')
        return self
```

**3. Use Field() for rich validation:**

```python
from pydantic import Field, constr, conint

class ProductCreate(BaseModel):
    name: str = Field(
        ...,  # Required
        min_length=1,
        max_length=255,
        description="Product name",
        examples=["Premium Coffee Beans"]
    )
    price: float = Field(
        ...,
        gt=0,  # Greater than 0
        le=10000,  # Less than or equal to 10000
        description="Price in USD"
    )
    quantity: int = Field(
        default=0,
        ge=0,  # Greater than or equal to 0
        description="Available quantity"
    )
    sku: constr(pattern=r'^[A-Z]{3}-\d{6}$') = Field(
        ...,
        description="Stock Keeping Unit (format: ABC-123456)"
    )
```

## Error Handling

### Standard HTTP Exceptions

Use appropriate status codes:

```python
from fastapi import HTTPException, status

# 400 Bad Request - Client error
if not valid_input:
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Invalid input: description of what's wrong"
    )

# 401 Unauthorized - Authentication required
raise HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Authentication required",
    headers={"WWW-Authenticate": "Bearer"}
)

# 403 Forbidden - Authenticated but no permission
raise HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="Insufficient permissions to perform this action"
)

# 404 Not Found - Resource doesn't exist
raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail=f"Resource with id {id} not found"
)

# 409 Conflict - Resource already exists or state conflict
raise HTTPException(
    status_code=status.HTTP_409_CONFLICT,
    detail="Email already registered"
)

# 422 Unprocessable Entity - Validation error (Pydantic handles this automatically)

# 500 Internal Server Error - Unexpected error
raise HTTPException(
    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    detail="An unexpected error occurred"
)
```

### Custom Exception Classes

For reusable error handling:

```python
class NotFoundException(HTTPException):
    """Resource not found"""
    def __init__(self, resource: str, id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} with id {id} not found"
        )

class UnauthorizedException(HTTPException):
    """User not authorized for this action"""
    def __init__(self, action: str):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Not authorized to {action}"
        )

# Usage
raise NotFoundException("User", user_id)
raise UnauthorizedException("delete this resource")
```

### Exception Handlers

Global error handling:

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle ValueError as 400 Bad Request"""
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Catch-all for unexpected errors"""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred"}
    )
```

## Authentication & Authorization

### Authentication Dependency

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Extract and validate JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception

    return user
```

### Authorization Dependencies

```python
async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Ensure user is active"""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user

async def require_premium(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require premium subscription"""
    if current_user.subscription_tier != "premium":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Premium subscription required"
        )
    return current_user

async def require_admin(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require admin role"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user
```

### Resource-Level Authorization

```python
def check_resource_ownership(resource: Model, user: User):
    """Verify user owns the resource"""
    if resource.user_id != user.id and not user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this resource"
        )

@router.delete("/{id}")
async def delete_routine(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    routine = db.query(Routine).filter(Routine.id == id).first()
    if not routine:
        raise HTTPException(status_code=404, detail="Routine not found")

    # Check ownership
    check_resource_ownership(routine, current_user)

    db.delete(routine)
    db.commit()
    return None
```

## Testing

### Test Structure (AAA Pattern)

```python
def test_create_user_success(client: TestClient, db: Session):
    """Test successful user creation"""
    # Arrange
    user_data = {
        "email": "test@example.com",
        "username": "testuser",
        "password": "SecurePass123"
    }

    # Act
    response = client.post("/api/users/", json=user_data)

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == user_data["email"]
    assert data["username"] == user_data["username"]
    assert "password" not in data  # Ensure password not exposed
    assert "id" in data
```

### Fixtures for Reusable Setup

```python
import pytest
from fastapi.testclient import TestClient

@pytest.fixture
def client():
    """Test client"""
    from main import app
    return TestClient(app)

@pytest.fixture
def test_user(db: Session):
    """Create a test user"""
    user = User(
        email="test@example.com",
        username="testuser",
        hashed_password=get_password_hash("password"),
        is_active=True,
        is_verified=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user
    db.delete(user)
    db.commit()

@pytest.fixture
def auth_headers(test_user: User):
    """Authentication headers"""
    token = create_access_token(data={"sub": test_user.email})
    return {"Authorization": f"Bearer {token}"}
```

### Test Coverage Guidelines

Test these scenarios for each endpoint:

1. **Happy path** - Everything works correctly
2. **Authentication** - Unauthenticated requests fail
3. **Authorization** - Unauthorized users can't access
4. **Validation** - Invalid data is rejected
5. **Not found** - Non-existent resources return 404
6. **Conflicts** - Duplicate resources handled correctly
7. **Edge cases** - Boundary conditions

## Performance

### Database Query Optimization

```python
from sqlalchemy.orm import joinedload, selectinload

# ❌ Bad: N+1 queries
users = db.query(User).all()
for user in users:
    print(user.routines)  # Separate query for each user!

# ✅ Good: Single query with join
users = db.query(User).options(
    joinedload(User.routines)
).all()

# ✅ Good: Select in load for large collections
users = db.query(User).options(
    selectinload(User.routines)
).all()
```

### Pagination

```python
from fastapi import Query

@router.get("/", response_model=List[ItemResponse])
async def list_items(
    skip: int = Query(0, ge=0, description="Number to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max items"),
    db: Session = Depends(get_db)
):
    """List items with pagination"""
    items = db.query(Item).offset(skip).limit(limit).all()
    return items
```

### Async/Await Best Practices

```python
# Use async for I/O-bound operations
@router.get("/external")
async def fetch_external_data():
    async with httpx.AsyncClient() as client:
        response = await client.get("https://api.example.com/data")
    return response.json()

# Don't use async for CPU-bound operations
@router.post("/process")
def process_data(data: List[int]):  # NOT async
    # CPU-intensive work
    result = heavy_computation(data)
    return result
```

## Documentation

### Endpoint Docstrings

```python
@router.post("/", response_model=UserResponse, status_code=201)
async def create_user(
    data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new user account

    Registers a new user in the system with the provided information.
    The email and username must be unique.

    Args:
        data: User registration data including email, username, and password

    Returns:
        Created user object with id and timestamps

    Raises:
        409: Email or username already exists
        422: Validation error (invalid email, weak password, etc.)

    Example:
        ```json
        {
            "email": "user@example.com",
            "username": "johndoe",
            "password": "SecurePass123"
        }
        ```
    """
    # Implementation
```

### OpenAPI Metadata

```python
from fastapi import FastAPI

app = FastAPI(
    title="FortiFlow API",
    description="Training routine management API for Fortnite players",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {
            "name": "authentication",
            "description": "User authentication and registration"
        },
        {
            "name": "routines",
            "description": "Training routine CRUD operations"
        }
    ]
)
```

## Security

### Input Validation

```python
# Always validate and sanitize input
from pydantic import field_validator

class CommentCreate(BaseModel):
    content: str = Field(..., max_length=1000)

    @field_validator('content')
    @classmethod
    def sanitize_content(cls, v: str) -> str:
        """Remove dangerous characters"""
        # Basic XSS prevention
        dangerous = ['<script', 'javascript:', 'onerror=']
        content_lower = v.lower()
        for pattern in dangerous:
            if pattern in content_lower:
                raise ValueError('Content contains forbidden patterns')
        return v.strip()
```

### SQL Injection Prevention

```python
# ✅ Good: SQLAlchemy ORM (parameterized queries)
user = db.query(User).filter(User.email == email).first()

# ✅ Good: SQLAlchemy Core with parameters
from sqlalchemy import text
result = db.execute(
    text("SELECT * FROM users WHERE email = :email"),
    {"email": email}
)

# ❌ Bad: String interpolation (SQL injection risk!)
query = f"SELECT * FROM users WHERE email = '{email}'"  # NEVER DO THIS
```

### Rate Limiting

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@router.post("/login")
@limiter.limit("5/minute")  # Max 5 requests per minute
async def login(
    request: Request,
    credentials: LoginRequest,
    db: Session = Depends(get_db)
):
    """Login with rate limiting"""
    # Implementation
```

### CORS Configuration

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://app.example.com"],  # Specific origins
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# ⚠️ Only use allow_origins=["*"] for localhost-only APIs
```

## Logging

### Structured Logging

```python
import logging

logger = logging.getLogger(__name__)

@router.post("/")
async def create_item(
    data: ItemCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    logger.info(
        f"User {current_user.id} creating item",
        extra={
            "user_id": current_user.id,
            "action": "create_item",
            "item_type": data.type
        }
    )

    try:
        item = Item(**data.model_dump(), user_id=current_user.id)
        db.add(item)
        db.commit()
        logger.info(f"Created item {item.id}")
        return item
    except Exception as e:
        logger.error(f"Failed to create item: {e}", exc_info=True)
        raise
```

## Summary Checklist

When creating an endpoint, ensure:

- [ ] Appropriate HTTP method and status codes
- [ ] Strong Pydantic validation with custom validators
- [ ] Proper error handling with meaningful messages
- [ ] Authentication and authorization as needed
- [ ] Comprehensive tests (happy path + error cases)
- [ ] Database query optimization (avoid N+1)
- [ ] Pagination for list endpoints
- [ ] Clear documentation and docstrings
- [ ] Logging for debugging and monitoring
- [ ] Security considerations (validation, SQL injection, XSS)
