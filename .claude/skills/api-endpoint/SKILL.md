---
name: api-endpoint
description: Create production-quality FastAPI endpoints following industry best practices. Use when adding new API endpoints, creating CRUD operations, implementing business logic, or need guidance on FastAPI architecture patterns. Supports layered architecture (Router-Service-Repository), strong Pydantic validation, comprehensive error handling, authentication/authorization, testing, and FortiFlow project conventions. Teaches clean architecture, type safety, security, and maintainability.
---

# API Endpoint Creation

Create production-quality FastAPI endpoints following industry best practices and FortiFlow conventions.

## Philosophy

This skill teaches **best practices first**, not just code generation. It guides you toward:

- **Clean architecture** - Layered separation of concerns (Router → Service → Repository)
- **Type safety** - Full type hints + strict Pydantic validation
- **Security** - Authentication, authorization, input validation, SQL injection prevention
- **Testability** - Comprehensive tests with pytest
- **Maintainability** - Clear code structure, logging, documentation

## Quick Start

### Generate Complete Endpoint (Recommended)

```bash
# CRUD endpoint with best practices (layered architecture, tests, validation)
python .claude/skills/api-endpoint/scripts/generate-endpoint.py comment --type crud

# Action-based endpoint (non-CRUD operations)
python .claude/skills/api-endpoint/scripts/generate-endpoint.py favorite --type action

# Premium-only endpoint
python .claude/skills/api-endpoint/scripts/generate-endpoint.py stats --type crud --premium

# Simple endpoint without layered architecture (for prototyping)
python .claude/skills/api-endpoint/scripts/generate-endpoint.py tag --type crud --no-layers
```

**What gets generated:**
- ✅ Router with proper HTTP methods and status codes
- ✅ Service layer (business logic) - optional with `--no-layers`
- ✅ Repository layer (data access) - optional with `--no-layers`
- ✅ Pydantic schemas with validation
- ✅ Comprehensive pytest tests
- ✅ TypeScript API client stubs
- ✅ TypeScript type definitions
- ✅ Router registration hints for main.py

### Manual Endpoint Creation

When you need full control or want to learn the patterns:

1. **Read best practices**: See [best-practices.md](references/best-practices.md)
2. **Follow FortiFlow conventions**: See [fortiflow-conventions.md](references/fortiflow-conventions.md)
3. **Create files manually** following the patterns
4. **Test thoroughly** with pytest

## Architecture Patterns

### Layered Architecture (Recommended for New Endpoints)

**When to use:**
- Complex business logic
- Multiple data sources
- Need for unit testing
- Reusable logic across endpoints

**Structure:**
```
Router (HTTP) → Service (Business Logic) → Repository (Data Access)
```

**Example:**
```python
# Router: Handle HTTP concerns only
@router.post("/", response_model=CommentResponse)
async def create_comment(
    data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    service = CommentService(db)
    return service.create_comment(data, current_user)

# Service: Business logic and validation
class CommentService:
    def create_comment(self, data: CommentCreate, user: User) -> Comment:
        # Validate business rules
        if not self._can_create_comment(user):
            raise HTTPException(403, "Comment limit reached")

        # Use repository for data access
        repo = CommentRepository(self.db)
        return repo.create(Comment(**data.model_dump(), user_id=user.id))

# Repository: Data access patterns
class CommentRepository:
    def create(self, comment: Comment) -> Comment:
        self.db.add(comment)
        self.db.commit()
        self.db.refresh(comment)
        return comment
```

### Simple Architecture (For Simple CRUD)

**When to use:**
- Straightforward CRUD
- No complex validation
- Prototyping
- Very simple business logic

**Example:**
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

## Key Best Practices

### 1. Strong Validation with Pydantic

```python
from pydantic import BaseModel, Field, field_validator

class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)

    @field_validator('content')
    @classmethod
    def content_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Content cannot be empty')
        return v.strip()
```

### 2. Professional Error Handling

```python
# Use appropriate HTTP status codes
raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail=f"Resource with id {id} not found"
)

# 400 - Bad Request (client error)
# 401 - Unauthorized (authentication required)
# 403 - Forbidden (authenticated but no permission)
# 404 - Not Found
# 409 - Conflict (duplicate/state conflict)
```

### 3. Authentication & Authorization

```python
from auth import get_current_active_user, require_premium

# Standard auth
@router.get("/")
async def endpoint(current_user: User = Depends(get_current_active_user)):
    pass

# Premium-only
@router.get("/premium")
async def premium_endpoint(current_user: User = Depends(require_premium)):
    pass

# Resource-level authorization
def check_ownership(resource, user):
    if resource.user_id != user.id and not user.is_admin:
        raise HTTPException(403, "Access denied")
```

### 4. Comprehensive Testing

```python
def test_create_resource_success(client, auth_headers):
    """Test successful creation (AAA pattern)"""
    # Arrange
    data = {"name": "Test"}

    # Act
    response = client.post("/api/resources/", json=data, headers=auth_headers)

    # Assert
    assert response.status_code == 201
    assert response.json()["name"] == "Test"
```

### 5. Type Safety

```python
from typing import List, Optional

# Full type hints
@router.get("/", response_model=List[ItemResponse])
async def list_items(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
) -> List[Item]:
    items = db.query(Item).offset(skip).limit(limit).all()
    return items
```

## FortiFlow-Specific Conventions

### French Field Names in Backend

```python
# Database models use French
class Routine(Base):
    nom = Column(String)      # "nom" = name
    duree = Column(Integer)   # "duree" = duration
```

### Frontend English

```typescript
// TypeScript uses English but keeps backend field names
interface Routine {
  nom: string;  // Keep backend field name
  duree: number;
  // English everywhere else
}
```

### VPS Backend Only

- Backend runs on VPS (72.61.166.22), not locally
- Test endpoints: `http://72.61.166.22/docs`
- Use `backend-deploy` skill to deploy changes

### Router Registration Pattern

```python
# main.py
app.include_router(resource.router, prefix="/api/resources", tags=["resources"])
```

## Common Tasks

### Create CRUD Endpoint

```bash
# Generate with layered architecture
python .claude/skills/api-endpoint/scripts/generate-endpoint.py resource --type crud

# Review generated files
# - backend/routers/resource.py
# - backend/services/resource_service.py (optional)
# - backend/repositories/resource_repository.py (optional)
# - backend/schemas/resource.py
# - backend/tests/test_resource.py

# Customize business logic in service layer
# Add database model to backend/models.py
# Run tests: pytest backend/tests/test_resource.py
# Deploy: Use backend-deploy skill
```

### Add Route to Existing Router

```python
# In backend/routers/existing.py

@router.post("/{id}/action", response_model=ActionResponse)
async def perform_action(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Perform custom action on resource

    Args:
        id: Resource ID

    Returns:
        Action result

    Raises:
        404: Resource not found
        403: Access denied
    """
    # Implementation
    pass
```

### Add Premium-Only Feature

```python
from auth import require_premium

@router.get("/premium-feature")
async def premium_feature(
    current_user: User = Depends(require_premium)
):
    """
    Premium-only endpoint

    Requires active premium subscription.
    """
    # Implementation
```

## Learning Resources

### Comprehensive Guides

- **[best-practices.md](references/best-practices.md)** - Complete FastAPI best practices guide
  - Architecture patterns (layered vs simple)
  - Validation with Pydantic
  - Error handling
  - Authentication & authorization
  - Testing strategies
  - Performance optimization
  - Security (SQL injection, XSS, rate limiting)
  - Documentation patterns

- **[fortiflow-conventions.md](references/fortiflow-conventions.md)** - Project-specific conventions
  - Naming conventions (French backend, English frontend)
  - Project structure
  - Authentication patterns
  - Router registration
  - Error response patterns
  - Testing patterns
  - Deployment context

### Quick Reference

**Endpoint checklist:**
- [ ] Appropriate HTTP method and status codes
- [ ] Strong Pydantic validation
- [ ] Proper error handling with meaningful messages
- [ ] Authentication/authorization as needed
- [ ] Comprehensive tests (happy path + errors)
- [ ] Database query optimization (pagination, joins)
- [ ] Clear docstrings and documentation
- [ ] Logging for debugging
- [ ] Security validation

## Examples

### Example 1: Simple CRUD

```bash
# Generate simple tag management
python .claude/skills/api-endpoint/scripts/generate-endpoint.py tag --type crud --no-layers

# Files generated:
# - backend/routers/tag.py (GET, POST, PUT, DELETE)
# - backend/schemas/tag.py (validation)
# - backend/tests/test_tag.py (comprehensive tests)
```

### Example 2: Complex Business Logic

```bash
# Generate comment system with moderation
python .claude/skills/api-endpoint/scripts/generate-endpoint.py comment --type crud

# Generated with layered architecture:
# - Router: HTTP handling
# - Service: Moderation logic, spam detection
# - Repository: Data access patterns
# - Tests: Unit + integration tests
```

### Example 3: Premium Feature

```bash
# Generate advanced statistics (premium-only)
python .claude/skills/api-endpoint/scripts/generate-endpoint.py analytics --type crud --premium

# Includes require_premium dependency
```

## Troubleshooting

### Import Errors

```bash
# Ensure models exist
# Add to backend/models.py:
class NewModel(Base):
    __tablename__ = "new_models"
    # ... fields
```

### Tests Failing

```bash
# Run specific test with verbose output
pytest backend/tests/test_resource.py -v -s

# Check fixtures are available
# Verify database session in conftest.py
```

### Router Not Registered

```python
# Add to main.py imports:
from routers import new_router

# Add router registration:
app.include_router(new_router.router, prefix="/api/resources", tags=["resources"])
```

## Scripts

- **generate-endpoint.py** - Complete endpoint generator
  - Generates router, service, repository, schemas, tests
  - Supports CRUD, action, and basic endpoint types
  - Optional layered architecture
  - Premium-only support
  - CLI with options: `--type`, `--premium`, `--no-layers`, `--no-auth`

## Next Steps After Generation

1. **Customize business logic** in service layer
2. **Add database models** to `backend/models.py` if needed
3. **Review and adjust** generated validation rules
4. **Run tests** to ensure everything works: `pytest backend/tests/test_resource.py`
5. **Update main.py** with router registration (hints provided)
6. **Add frontend integration** (stubs generated)
7. **Deploy** using `backend-deploy` skill
8. **Test on VPS**: `http://72.61.166.22/docs`

## Philosophy: Best Practices Over Quick Hacks

This skill prioritizes:

✅ **Long-term maintainability** over quick hacks
✅ **Type safety** over dynamic typing
✅ **Testability** over speed of initial development
✅ **Security** over convenience
✅ **Clear architecture** over "just make it work"

The generated code may seem "overkill" for simple features, but it scales beautifully as your project grows.
