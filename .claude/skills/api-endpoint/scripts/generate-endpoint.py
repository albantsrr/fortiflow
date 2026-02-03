#!/usr/bin/env python3
"""
API Endpoint Generator with Best Practices

Generates FastAPI endpoints following industry best practices:
- Layered architecture (Router → Service → Repository)
- Strong validation with Pydantic
- Professional error handling
- Comprehensive tests
- Full type safety
"""

import os
import sys
import re
from pathlib import Path
from typing import Optional, List
import argparse


class EndpointGenerator:
    """Generates API endpoints following best practices"""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.backend_root = project_root / "backend"
        self.frontend_root = project_root / "frontend"

    def generate(
        self,
        resource_name: str,
        endpoint_type: str = "crud",
        auth_required: bool = True,
        premium_only: bool = False,
        use_layered_architecture: bool = True,
    ):
        """
        Generate a complete API endpoint with all necessary files

        Args:
            resource_name: Name of the resource (e.g., "comment", "favorite")
            endpoint_type: Type of endpoint ("crud", "action", "webhook")
            auth_required: Whether authentication is required
            premium_only: Whether endpoint is premium-only
            use_layered_architecture: Use Service/Repository pattern
        """
        print(f"🚀 Generating {endpoint_type} endpoint for: {resource_name}")
        print(f"   Auth required: {auth_required}")
        print(f"   Premium only: {premium_only}")
        print(f"   Layered architecture: {use_layered_architecture}\n")

        # Convert resource name to different cases
        resource_snake = self._to_snake_case(resource_name)
        resource_pascal = self._to_pascal_case(resource_name)
        resource_plural = self._pluralize(resource_snake)

        # Generate backend files
        self._generate_router(resource_snake, resource_pascal, endpoint_type, auth_required, premium_only)

        if use_layered_architecture:
            self._generate_service(resource_snake, resource_pascal)
            self._generate_repository(resource_snake, resource_pascal)

        self._generate_schemas(resource_snake, resource_pascal)
        self._generate_tests(resource_snake, resource_pascal, endpoint_type)

        # Generate frontend files
        self._generate_api_client(resource_snake, resource_pascal)
        self._generate_types(resource_snake, resource_pascal)

        # Update main.py
        self._update_main_py(resource_plural, resource_snake)

        print("\n✅ Endpoint generated successfully!")
        print("\n📋 Next steps:")
        print("   1. Review generated files and customize business logic")
        print("   2. Add database models to backend/models.py if needed")
        print("   3. Run tests: pytest backend/tests/test_" + resource_snake + ".py")
        print("   4. Test API: http://localhost:3000/docs")

    def _generate_router(self, resource_snake: str, resource_pascal: str, endpoint_type: str, auth_required: bool, premium_only: bool):
        """Generate router file with best practices"""
        router_path = self.backend_root / "routers" / f"{resource_snake}.py"

        # Read template based on endpoint type
        template_path = Path(__file__).parent.parent / "assets" / "router-template.py"

        if endpoint_type == "crud":
            content = self._generate_crud_router(resource_snake, resource_pascal, auth_required, premium_only)
        elif endpoint_type == "action":
            content = self._generate_action_router(resource_snake, resource_pascal, auth_required, premium_only)
        else:
            content = self._generate_basic_router(resource_snake, resource_pascal, auth_required, premium_only)

        router_path.write_text(content)
        print(f"✅ Created router: {router_path}")

    def _generate_crud_router(self, resource_snake: str, resource_pascal: str, auth_required: bool, premium_only: bool) -> str:
        """Generate CRUD router with best practices"""
        auth_import = "get_current_active_user, require_premium" if premium_only else "get_current_active_user"
        auth_dep = "require_premium" if premium_only else "get_current_active_user"

        return f'''"""
{resource_pascal} API endpoints

Provides CRUD operations for {resource_snake} resources following REST principles.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import {resource_pascal}, User
from auth import {auth_import}
from schemas.{resource_snake} import {resource_pascal}Create, {resource_pascal}Update, {resource_pascal}Response
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/", response_model=List[{resource_pascal}Response])
async def list_{resource_snake}s(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=100, description="Maximum number of records to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends({auth_dep}),
):
    """
    List all {resource_snake}s with pagination

    Returns a paginated list of {resource_snake}s accessible by the current user.
    """
    logger.info(f"User {{current_user.id}} listing {resource_snake}s")

    # TODO: Implement list logic
    {resource_snake}s = db.query({resource_pascal}).offset(skip).limit(limit).all()
    return {resource_snake}s


@router.get("/{{id}}", response_model={resource_pascal}Response)
async def get_{resource_snake}(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends({auth_dep}),
):
    """
    Get a specific {resource_snake} by ID

    Returns the {resource_snake} if it exists and the user has access.

    Raises:
        404: {resource_pascal} not found
        403: User doesn't have access to this {resource_snake}
    """
    logger.info(f"User {{current_user.id}} fetching {resource_snake} {{id}}")

    {resource_snake} = db.query({resource_pascal}).filter({resource_pascal}.id == id).first()

    if not {resource_snake}:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="{resource_pascal} not found"
        )

    # TODO: Check ownership/permissions
    # if {resource_snake}.user_id != current_user.id:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="Access denied"
    #     )

    return {resource_snake}


@router.post("/", response_model={resource_pascal}Response, status_code=status.HTTP_201_CREATED)
async def create_{resource_snake}(
    data: {resource_pascal}Create,
    db: Session = Depends(get_db),
    current_user: User = Depends({auth_dep}),
):
    """
    Create a new {resource_snake}

    Creates a new {resource_snake} owned by the current user.

    Raises:
        400: Invalid data or business rule violation
        422: Validation error
    """
    logger.info(f"User {{current_user.id}} creating {resource_snake}")

    # TODO: Implement creation logic
    new_{resource_snake} = {resource_pascal}(
        **data.model_dump(),
        user_id=current_user.id
    )

    db.add(new_{resource_snake})
    db.commit()
    db.refresh(new_{resource_snake})

    logger.info(f"Created {resource_snake} {{new_{resource_snake}.id}}")
    return new_{resource_snake}


@router.put("/{{id}}", response_model={resource_pascal}Response)
async def update_{resource_snake}(
    id: int,
    data: {resource_pascal}Update,
    db: Session = Depends(get_db),
    current_user: User = Depends({auth_dep}),
):
    """
    Update an existing {resource_snake}

    Updates the {resource_snake} with the provided data. Only the owner can update.

    Raises:
        404: {resource_pascal} not found
        403: User doesn't own this {resource_snake}
    """
    logger.info(f"User {{current_user.id}} updating {resource_snake} {{id}}")

    {resource_snake} = db.query({resource_pascal}).filter({resource_pascal}.id == id).first()

    if not {resource_snake}:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="{resource_pascal} not found"
        )

    # TODO: Check ownership
    # if {resource_snake}.user_id != current_user.id:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="Only the owner can update this {resource_snake}"
    #     )

    # Update fields (exclude None values)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr({resource_snake}, field, value)

    db.commit()
    db.refresh({resource_snake})

    logger.info(f"Updated {resource_snake} {{id}}")
    return {resource_snake}


@router.delete("/{{id}}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_{resource_snake}(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends({auth_dep}),
):
    """
    Delete a {resource_snake}

    Permanently deletes the {resource_snake}. Only the owner can delete.

    Raises:
        404: {resource_pascal} not found
        403: User doesn't own this {resource_snake}
    """
    logger.info(f"User {{current_user.id}} deleting {resource_snake} {{id}}")

    {resource_snake} = db.query({resource_pascal}).filter({resource_pascal}.id == id).first()

    if not {resource_snake}:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="{resource_pascal} not found"
        )

    # TODO: Check ownership
    # if {resource_snake}.user_id != current_user.id:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="Only the owner can delete this {resource_snake}"
    #     )

    db.delete({resource_snake})
    db.commit()

    logger.info(f"Deleted {resource_snake} {{id}}")
    return None
'''

    def _generate_action_router(self, resource_snake: str, resource_pascal: str, auth_required: bool, premium_only: bool) -> str:
        """Generate action-based router (non-CRUD operations)"""
        auth_dep = "require_premium" if premium_only else "get_current_active_user"

        return f'''"""
{resource_pascal} API endpoints

Provides action-based operations for {resource_snake}.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import User
from auth import get_current_active_user{"_require_premium" if premium_only else ""}
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/{{resource_id}}/action", status_code=status.HTTP_200_OK)
async def perform_action(
    resource_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends({auth_dep}),
):
    """
    Perform action on resource

    TODO: Describe the action

    Args:
        resource_id: ID of the resource to act on

    Returns:
        Result of the action

    Raises:
        404: Resource not found
        400: Action cannot be performed
    """
    logger.info(f"User {{current_user.id}} performing action on {{resource_id}}")

    # TODO: Implement action logic

    return {{"success": True, "message": "Action performed"}}
'''

    def _generate_basic_router(self, resource_snake: str, resource_pascal: str, auth_required: bool, premium_only: bool) -> str:
        """Generate basic router template"""
        return f'''"""
{resource_pascal} API endpoints

TODO: Describe the purpose of this endpoint
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import User
from auth import get_current_active_user
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/")
async def example_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Example endpoint

    TODO: Implement endpoint logic
    """
    return {{"message": "Endpoint not implemented yet"}}
'''

    def _generate_service(self, resource_snake: str, resource_pascal: str):
        """Generate service layer (business logic)"""
        service_dir = self.backend_root / "services"
        service_dir.mkdir(exist_ok=True)

        service_path = service_dir / f"{resource_snake}_service.py"
        content = f'''"""
{resource_pascal} Service Layer

Contains business logic for {resource_snake} operations.
Keeps routers thin and testable.
"""

from sqlalchemy.orm import Session
from models import {resource_pascal}, User
from schemas.{resource_snake} import {resource_pascal}Create, {resource_pascal}Update
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)


class {resource_pascal}Service:
    """Service for {resource_snake} business logic"""

    def __init__(self, db: Session):
        self.db = db

    def create_{resource_snake}(self, data: {resource_pascal}Create, user: User) -> {resource_pascal}:
        """
        Create a new {resource_snake} with business logic validation

        Args:
            data: {resource_pascal} creation data
            user: User creating the {resource_snake}

        Returns:
            Created {resource_snake}

        Raises:
            HTTPException: If business rules are violated
        """
        logger.info(f"Creating {resource_snake} for user {{user.id}}")

        # TODO: Add business logic validation
        # Example: Check limits, validate relationships, etc.

        new_{resource_snake} = {resource_pascal}(
            **data.model_dump(),
            user_id=user.id
        )

        self.db.add(new_{resource_snake})
        self.db.commit()
        self.db.refresh(new_{resource_snake})

        return new_{resource_snake}

    def get_{resource_snake}_with_access_check(self, {resource_snake}_id: int, user: User) -> {resource_pascal}:
        """
        Get {resource_snake} with access control

        Args:
            {resource_snake}_id: ID of the {resource_snake}
            user: User requesting access

        Returns:
            {resource_pascal} if user has access

        Raises:
            HTTPException: If not found or access denied
        """
        {resource_snake} = self.db.query({resource_pascal}).filter(
            {resource_pascal}.id == {resource_snake}_id
        ).first()

        if not {resource_snake}:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="{resource_pascal} not found"
            )

        # TODO: Implement access check logic
        # if {resource_snake}.user_id != user.id and not user.is_admin:
        #     raise HTTPException(
        #         status_code=status.HTTP_403_FORBIDDEN,
        #         detail="Access denied"
        #     )

        return {resource_snake}
'''

        service_path.write_text(content)
        print(f"✅ Created service: {service_path}")

    def _generate_repository(self, resource_snake: str, resource_pascal: str):
        """Generate repository layer (data access)"""
        repo_dir = self.backend_root / "repositories"
        repo_dir.mkdir(exist_ok=True)

        repo_path = repo_dir / f"{resource_snake}_repository.py"
        content = f'''"""
{resource_pascal} Repository

Data access layer for {resource_snake} operations.
Abstracts database queries from business logic.
"""

from sqlalchemy.orm import Session
from models import {resource_pascal}
from typing import List, Optional


class {resource_pascal}Repository:
    """Repository for {resource_snake} data access"""

    def __init__(self, db: Session):
        self.db = db

    def get_all(self, skip: int = 0, limit: int = 100) -> List[{resource_pascal}]:
        """Get all {resource_snake}s with pagination"""
        return self.db.query({resource_pascal}).offset(skip).limit(limit).all()

    def get_by_id(self, {resource_snake}_id: int) -> Optional[{resource_pascal}]:
        """Get {resource_snake} by ID"""
        return self.db.query({resource_pascal}).filter(
            {resource_pascal}.id == {resource_snake}_id
        ).first()

    def get_by_user(self, user_id: int, skip: int = 0, limit: int = 100) -> List[{resource_pascal}]:
        """Get all {resource_snake}s for a specific user"""
        return self.db.query({resource_pascal}).filter(
            {resource_pascal}.user_id == user_id
        ).offset(skip).limit(limit).all()

    def create(self, {resource_snake}: {resource_pascal}) -> {resource_pascal}:
        """Create a new {resource_snake}"""
        self.db.add({resource_snake})
        self.db.commit()
        self.db.refresh({resource_snake})
        return {resource_snake}

    def update(self, {resource_snake}: {resource_pascal}) -> {resource_pascal}:
        """Update an existing {resource_snake}"""
        self.db.commit()
        self.db.refresh({resource_snake})
        return {resource_snake}

    def delete(self, {resource_snake}: {resource_pascal}) -> None:
        """Delete a {resource_snake}"""
        self.db.delete({resource_snake})
        self.db.commit()
'''

        repo_path.write_text(content)
        print(f"✅ Created repository: {repo_path}")

    def _generate_schemas(self, resource_snake: str, resource_pascal: str):
        """Generate Pydantic schemas with validation"""
        schemas_dir = self.backend_root / "schemas"
        schemas_dir.mkdir(exist_ok=True)

        schema_path = schemas_dir / f"{resource_snake}.py"
        content = f'''"""
{resource_pascal} Pydantic Schemas

Defines validation and serialization models for {resource_snake}.
"""

from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional
from datetime import datetime


class {resource_pascal}Base(BaseModel):
    """Base schema with common fields"""
    name: str = Field(..., min_length=1, max_length=255, description="Name of the {resource_snake}")
    description: Optional[str] = Field(None, max_length=1000, description="Optional description")

    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        """Validate name is not just whitespace"""
        if not v.strip():
            raise ValueError('Name cannot be empty or whitespace')
        return v.strip()


class {resource_pascal}Create({resource_pascal}Base):
    """Schema for creating a {resource_snake}"""
    pass


class {resource_pascal}Update(BaseModel):
    """Schema for updating a {resource_snake} (all fields optional)"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)

    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        """Validate name if provided"""
        if v is not None and not v.strip():
            raise ValueError('Name cannot be empty or whitespace')
        return v.strip() if v else v


class {resource_pascal}Response({resource_pascal}Base):
    """Schema for {resource_snake} responses"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
'''

        schema_path.write_text(content)
        print(f"✅ Created schemas: {schema_path}")

    def _generate_tests(self, resource_snake: str, resource_pascal: str, endpoint_type: str):
        """Generate comprehensive tests"""
        tests_dir = self.backend_root / "tests"
        tests_dir.mkdir(exist_ok=True)

        test_path = tests_dir / f"test_{resource_snake}.py"
        content = f'''"""
Tests for {resource_pascal} endpoints

Tests follow AAA pattern (Arrange, Act, Assert) and cover:
- Happy path scenarios
- Error cases
- Edge cases
- Authorization checks
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from main import app
from models import {resource_pascal}, User
from auth import create_access_token

client = TestClient(app)


@pytest.fixture
def test_user(db: Session):
    """Create a test user"""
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
    """Get authentication headers"""
    token = create_access_token(data={{"sub": test_user.email}})
    return {{"Authorization": f"Bearer {{token}}"}}


class Test{resource_pascal}Create:
    """Tests for creating {resource_snake}s"""

    def test_create_{resource_snake}_success(self, auth_headers):
        """Test successful {resource_snake} creation"""
        # Arrange
        data = {{
            "name": "Test {resource_pascal}",
            "description": "Test description"
        }}

        # Act
        response = client.post("/api/{resource_snake}s/", json=data, headers=auth_headers)

        # Assert
        assert response.status_code == 201
        result = response.json()
        assert result["name"] == data["name"]
        assert result["description"] == data["description"]
        assert "id" in result

    def test_create_{resource_snake}_missing_required_field(self, auth_headers):
        """Test creation fails with missing required field"""
        # Arrange
        data = {{"description": "Missing name"}}

        # Act
        response = client.post("/api/{resource_snake}s/", json=data, headers=auth_headers)

        # Assert
        assert response.status_code == 422

    def test_create_{resource_snake}_unauthorized(self):
        """Test creation fails without authentication"""
        # Arrange
        data = {{"name": "Test", "description": "Test"}}

        # Act
        response = client.post("/api/{resource_snake}s/", json=data)

        # Assert
        assert response.status_code == 401


class Test{resource_pascal}List:
    """Tests for listing {resource_snake}s"""

    def test_list_{resource_snake}s_empty(self, auth_headers):
        """Test listing when no {resource_snake}s exist"""
        # Act
        response = client.get("/api/{resource_snake}s/", headers=auth_headers)

        # Assert
        assert response.status_code == 200
        assert response.json() == []

    def test_list_{resource_snake}s_with_pagination(self, auth_headers, db: Session, test_user: User):
        """Test pagination works correctly"""
        # Arrange
        for i in range(5):
            {resource_snake} = {resource_pascal}(
                name=f"Test {{i}}",
                user_id=test_user.id
            )
            db.add({resource_snake})
        db.commit()

        # Act
        response = client.get("/api/{resource_snake}s/?skip=2&limit=2", headers=auth_headers)

        # Assert
        assert response.status_code == 200
        result = response.json()
        assert len(result) == 2


class Test{resource_pascal}GetById:
    """Tests for getting a specific {resource_snake}"""

    def test_get_{resource_snake}_success(self, auth_headers, db: Session, test_user: User):
        """Test getting an existing {resource_snake}"""
        # Arrange
        {resource_snake} = {resource_pascal}(name="Test", user_id=test_user.id)
        db.add({resource_snake})
        db.commit()
        db.refresh({resource_snake})

        # Act
        response = client.get(f"/api/{resource_snake}s/{{{resource_snake}.id}}", headers=auth_headers)

        # Assert
        assert response.status_code == 200
        result = response.json()
        assert result["id"] == {resource_snake}.id
        assert result["name"] == "Test"

    def test_get_{resource_snake}_not_found(self, auth_headers):
        """Test 404 when {resource_snake} doesn't exist"""
        # Act
        response = client.get("/api/{resource_snake}s/99999", headers=auth_headers)

        # Assert
        assert response.status_code == 404


class Test{resource_pascal}Update:
    """Tests for updating {resource_snake}s"""

    def test_update_{resource_snake}_success(self, auth_headers, db: Session, test_user: User):
        """Test successful update"""
        # Arrange
        {resource_snake} = {resource_pascal}(name="Original", user_id=test_user.id)
        db.add({resource_snake})
        db.commit()
        db.refresh({resource_snake})

        update_data = {{"name": "Updated"}}

        # Act
        response = client.put(
            f"/api/{resource_snake}s/{{{resource_snake}.id}}",
            json=update_data,
            headers=auth_headers
        )

        # Assert
        assert response.status_code == 200
        result = response.json()
        assert result["name"] == "Updated"


class Test{resource_pascal}Delete:
    """Tests for deleting {resource_snake}s"""

    def test_delete_{resource_snake}_success(self, auth_headers, db: Session, test_user: User):
        """Test successful deletion"""
        # Arrange
        {resource_snake} = {resource_pascal}(name="To Delete", user_id=test_user.id)
        db.add({resource_snake})
        db.commit()
        db.refresh({resource_snake})

        # Act
        response = client.delete(f"/api/{resource_snake}s/{{{resource_snake}.id}}", headers=auth_headers)

        # Assert
        assert response.status_code == 204

        # Verify it's actually deleted
        deleted = db.query({resource_pascal}).filter({resource_pascal}.id == {resource_snake}.id).first()
        assert deleted is None
'''

        test_path.write_text(content)
        print(f"✅ Created tests: {test_path}")

    def _generate_api_client(self, resource_snake: str, resource_pascal: str):
        """Generate TypeScript API client functions"""
        api_file = self.frontend_root / "src" / "services" / "api.ts"

        if not api_file.exists():
            print(f"⚠️  API file not found: {api_file}")
            return

        # TODO: Append to existing api.ts
        print(f"⚠️  Manual step: Add API functions to {api_file}")
        print(f"    See generated functions in comments above")

    def _generate_types(self, resource_snake: str, resource_pascal: str):
        """Generate TypeScript types"""
        types_file = self.frontend_root / "src" / "types" / "index.ts"

        if not types_file.exists():
            print(f"⚠️  Types file not found: {types_file}")
            return

        # TODO: Append to existing types
        print(f"⚠️  Manual step: Add types to {types_file}")

    def _update_main_py(self, resource_plural: str, resource_snake: str):
        """Update main.py to register the new router"""
        main_file = self.backend_root / "main.py"

        if not main_file.exists():
            print(f"⚠️  main.py not found: {main_file}")
            return

        content = main_file.read_text()

        # Add import
        import_line = f"from routers import {resource_snake}"
        if import_line not in content:
            # Find existing imports and add after them
            print(f"⚠️  Manual step: Add to main.py imports: {import_line}")

        # Add router registration
        router_line = f'app.include_router({resource_snake}.router, prefix="/api/{resource_plural}", tags=["{resource_plural}"])'
        if router_line not in content:
            print(f"⚠️  Manual step: Add to main.py routers: {router_line}")

    # Helper methods
    def _to_snake_case(self, name: str) -> str:
        """Convert to snake_case"""
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()

    def _to_pascal_case(self, name: str) -> str:
        """Convert to PascalCase"""
        return ''.join(word.capitalize() for word in name.replace('_', ' ').replace('-', ' ').split())

    def _pluralize(self, word: str) -> str:
        """Simple pluralization"""
        if word.endswith('y'):
            return word[:-1] + 'ies'
        elif word.endswith('s'):
            return word + 'es'
        else:
            return word + 's'


def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Generate FastAPI endpoints with best practices"
    )
    parser.add_argument("resource", help="Resource name (e.g., comment, favorite)")
    parser.add_argument(
        "--type",
        choices=["crud", "action", "basic"],
        default="crud",
        help="Type of endpoint to generate"
    )
    parser.add_argument("--no-auth", action="store_true", help="Don't require authentication")
    parser.add_argument("--premium", action="store_true", help="Require premium subscription")
    parser.add_argument(
        "--no-layers",
        action="store_true",
        help="Skip service/repository layers (simple router only)"
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=Path.cwd(),
        help="Project root directory"
    )

    args = parser.parse_args()

    generator = EndpointGenerator(args.project_root)
    generator.generate(
        resource_name=args.resource,
        endpoint_type=args.type,
        auth_required=not args.no_auth,
        premium_only=args.premium,
        use_layered_architecture=not args.no_layers,
    )


if __name__ == "__main__":
    main()
