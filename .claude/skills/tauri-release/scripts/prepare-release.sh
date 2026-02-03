#!/bin/bash

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get new version from argument
NEW_VERSION=$1

if [ -z "$NEW_VERSION" ]; then
    echo -e "${RED}Error: Version argument required${NC}"
    echo "Usage: $0 <version>"
    echo "Example: $0 1.2.0"
    exit 1
fi

# Validate version format (semver)
if ! [[ "$NEW_VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo -e "${RED}Error: Invalid version format${NC}"
    echo "Version must be in format: X.Y.Z (e.g., 1.2.0)"
    exit 1
fi

echo -e "${GREEN}🚀 FortiFlow Release Preparation${NC}"
echo "Target version: $NEW_VERSION"
echo

# Check if git working directory is clean
if [ -n "$(git status --porcelain)" ]; then
    echo -e "${RED}Error: Git working directory not clean${NC}"
    echo "Please commit or stash your changes first"
    git status --short
    exit 1
fi

# Get current branch
CURRENT_BRANCH=$(git branch --show-current)
if [ "$CURRENT_BRANCH" != "main" ]; then
    echo -e "${YELLOW}Warning: Not on main branch (current: $CURRENT_BRANCH)${NC}"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Check if version already exists
if git tag | grep -q "^v$NEW_VERSION$"; then
    echo -e "${RED}Error: Version tag v$NEW_VERSION already exists${NC}"
    exit 1
fi

echo -e "${GREEN}✓${NC} Pre-checks passed"
echo

# Update package.json version
echo "📝 Updating frontend/package.json..."
cd frontend
npm version "$NEW_VERSION" --no-git-tag-version
cd ..

# Update tauri.conf.json version
echo "📝 Updating frontend/src-tauri/tauri.conf.json..."
TAURI_CONF="frontend/src-tauri/tauri.conf.json"
sed -i "s/\"version\": \"[^\"]*\"/\"version\": \"$NEW_VERSION\"/" "$TAURI_CONF"

echo -e "${GREEN}✓${NC} Version files updated"
echo

# Show diff
echo "📋 Changes to be committed:"
git diff frontend/package.json frontend/src-tauri/tauri.conf.json
echo

# Confirm before committing
read -p "Commit these changes? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Aborted. Rolling back changes...${NC}"
    git checkout frontend/package.json frontend/src-tauri/tauri.conf.json
    exit 1
fi

# Commit version bump
echo "📦 Creating commit..."
git add frontend/package.json frontend/src-tauri/tauri.conf.json
git commit -m "chore: Release v$NEW_VERSION"

# Create tag
echo "🏷️  Creating tag v$NEW_VERSION..."
git tag -a "v$NEW_VERSION" -m "Release v$NEW_VERSION"

echo -e "${GREEN}✓${NC} Commit and tag created"
echo

# Push to remote
echo "🚀 Pushing to remote..."
echo "This will trigger GitHub Actions build workflow"
read -p "Push commit and tag to origin? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Skipped push. You can manually push later with:${NC}"
    echo "  git push origin $CURRENT_BRANCH"
    echo "  git push origin v$NEW_VERSION"
    exit 0
fi

git push origin "$CURRENT_BRANCH"
git push origin "v$NEW_VERSION"

echo
echo -e "${GREEN}✅ Release v$NEW_VERSION prepared successfully!${NC}"
echo
echo "Next steps:"
echo "  1. Monitor GitHub Actions: https://github.com/albantsrr/ftn-grind/actions"
echo "  2. Verify build completes successfully"
echo "  3. Check GitHub Release: https://github.com/albantsrr/ftn-grind/releases/tag/v$NEW_VERSION"
echo "  4. Test auto-updater in production app"
echo
echo "If something goes wrong, rollback with:"
echo "  ./.claude/skills/tauri-release/scripts/rollback-release.sh v$NEW_VERSION"
