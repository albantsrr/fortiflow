# FortiFlow-Specific Conventions

Project-specific patterns and conventions for FortiFlow API development.

## Naming Conventions

### Database/Backend: French Field Names

FortiFlow uses French field names in database models and backend:

```python
# SQLAlchemy Model
class Routine(Base):
    __tablename__ = "routines"

    id = Column(Integer, primary_key=True)
    nom = Column(String, nullable=False)  # French: "nom" = name
    duree = Column(Integer)               # French: "duree" = duration
    code_map = Column(String)             # Map code
    tips = Column(String)                 # Tips (English word, but treated as French context)
```

**Common French fields:**
- `nom` → name
- `duree` → duration
- `code_map` → map code
- `tips` → tips/hints

### Frontend: English Everywhere

Frontend uses English for all code, variables, and UI:

```typescript
interface Routine {
  id: number;
  nom: string;  // Keep backend field name
  date: string;
  sound_type: string;
  // ... English naming
}
```

**Important:** When creating Pydantic response models, field names match the database (French), but documentation should be in English.

## Project Structure

```
backend/
├── main.py                 # FastAPI app + router registration
├── database.py             # DB session management
├── models.py               # SQLAlchemy ORM + Pydantic schemas (combined file)
├── auth.py                 # Authentication dependencies
├── config.py               # Environment variables + constants
├── routers/                # API endpoints
│   ├── auth.py
│   ├── routines.py
│   ├── tags.py
│   └── ...
├── services/               # Business logic (optional, recommended for new endpoints)
├── repositories/           # Data access (optional, recommended for new endpoints)
├── schemas/                # Pydantic schemas (recommended for new endpoints)
└── tests/                  # Pytest tests

frontend/
├── src/
│   ├── services/
│   │   └── api.ts          # API client functions
│   ├── types/
│   │   └── index.ts        # TypeScript interfaces
│   └── ...
```

## Authentication Pattern

### Standard Auth Dependency

```python
from auth import get_current_active_user

@router.get("/")
async def endpoint(
    current_user: User = Depends(get_current_active_user)
):
    # User is authenticated and active
    pass
```

### Premium-Only Endpoints

```python
from auth import require_premium

@router.get("/premium-feature")
async def premium_endpoint(
    current_user: User = Depends(require_premium)
):
    # User must have subscription_tier == "premium"
    pass
```

### Public Endpoints (No Auth)

```python
@router.get("/public")
async def public_endpoint():
    # No authentication required
    pass
```

## Database Session Pattern

Always use dependency injection for database sessions:

```python
from sqlalchemy.orm import Session
from database import get_db

@router.post("/")
async def endpoint(
    db: Session = Depends(get_db)
):
    # Use db for queries
    items = db.query(Model).all()
    return items
```

## Router Registration

Add new routers to `main.py`:

```python
# In imports
from routers import auth, routines, tags, new_router

# Router registration
app.include_router(new_router.router, prefix="/api/resource", tags=["resource"])
```

**Convention:**
- Prefix: `/api/{resource_plural}`
- Tags: `["{resource_plural}"]` (lowercase, plural)

## Response Models

### Use Pydantic response models

```python
from models import RoutineResponse

@router.get("/{id}", response_model=RoutineResponse)
async def get_routine(id: int, db: Session = Depends(get_db)):
    routine = db.query(Routine).filter(Routine.id == id).first()
    if not routine:
        raise HTTPException(status_code=404, detail="Routine not found")
    return routine  # Automatically serialized using RoutineResponse
```

## Logging Pattern

Use structured logging:

```python
import logging

logger = logging.getLogger(__name__)

@router.post("/")
async def endpoint(current_user: User = Depends(get_current_active_user)):
    logger.info(f"User {current_user.id} performing action")

    try:
        # ... operation
        logger.info(f"Action completed successfully")
    except Exception as e:
        logger.error(f"Action failed: {e}", exc_info=True)
        raise
```

## Error Response Pattern

Consistent error messages:

```python
# Not found
raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail=f"{ResourceName} with id {id} not found"
)

# Forbidden (ownership check)
raise HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="Only the owner can perform this action"
)

# Bad request (validation/business rule)
raise HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST,
    detail="Clear explanation of what went wrong"
)
```

## Subscription Limits

Check subscription limits using config:

```python
from config import SubscriptionLimits

# Check routine limit for free users
if current_user.subscription_tier == "free":
    routine_count = db.query(Routine).filter(
        Routine.user_id == current_user.id
    ).count()

    if routine_count >= SubscriptionLimits.FREE_MAX_ROUTINES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Free tier limited to {SubscriptionLimits.FREE_MAX_ROUTINES} routines. Upgrade to Premium for unlimited."
        )
```

## Frontend API Client Pattern

Add to `frontend/src/services/api.ts`:

```typescript
// In api object
export const api = {
  // ... existing methods

  // New endpoint
  async createResource(data: ResourceCreate): Promise<Resource> {
    const response = await fetchWithAuth(`${API_URL}/api/resources/`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to create resource');
    return response.json();
  },
};
```

## TypeScript Types Pattern

Add to `frontend/src/types/index.ts`:

```typescript
export interface Resource {
  id: number;
  nom: string;  // Keep French backend field name
  user_id: number;
  created_at: string;
}

export interface ResourceCreate {
  nom: string;
  // Only fields needed for creation
}
```

## Testing Pattern

```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

@pytest.fixture
def test_user(db: Session):
    """Create test user"""
    user = User(
        email="test@example.com",
        username="testuser",
        hashed_password="hashed",
        is_active=True,
        is_verified=True,
        subscription_tier="free"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@pytest.fixture
def auth_headers(test_user: User):
    """Get auth headers for test user"""
    from auth import create_access_token
    token = create_access_token(data={"sub": test_user.email})
    return {"Authorization": f"Bearer {token}"}

def test_endpoint(auth_headers):
    """Test endpoint with authentication"""
    response = client.get("/api/endpoint/", headers=auth_headers)
    assert response.status_code == 200
```

## VPS Deployment Context

- **Backend runs ONLY on VPS** (72.61.166.22), not locally
- Frontend (dev and Tauri) connects to VPS backend
- Database: SQLite (dev), PostgreSQL (prod on VPS)
- After creating endpoints, test with: `http://72.61.166.22/docs`

## Configuration Constants

Use centralized config from `config.py`:

```python
from config import (
    SubscriptionLimits,
    CommunitySettings,
    RatingSettings,
    GradeRequirements
)

# Example: Check rating range
if not RatingSettings.MIN_RATING <= rating <= RatingSettings.MAX_RATING:
    raise HTTPException(
        status_code=400,
        detail=f"Rating must be between {RatingSettings.MIN_RATING} and {RatingSettings.MAX_RATING}"
    )
```

## Workflow Summary

When creating a new endpoint:

1. Generate with `generate-endpoint.py` script
2. Review and customize business logic
3. Add database models to `models.py` if needed (with French field names)
4. Test locally with pytest
5. Deploy to VPS using `backend-deploy` skill
6. Test on VPS: `http://72.61.166.22/docs`
