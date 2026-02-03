#!/bin/bash

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get tag to rollback from argument
TAG=$1

if [ -z "$TAG" ]; then
    echo -e "${RED}Error: Tag argument required${NC}"
    echo "Usage: $0 <tag>"
    echo "Example: $0 v1.2.0"
    echo
    echo "Available tags:"
    git tag | tail -5
    exit 1
fi

# Remove 'v' prefix if present for version
VERSION="${TAG#v}"

echo -e "${YELLOW}⚠️  FortiFlow Release Rollback${NC}"
echo "Target tag: $TAG"
echo

# Check if tag exists
if ! git tag | grep -q "^$TAG$"; then
    echo -e "${RED}Error: Tag $TAG does not exist${NC}"
    echo "Available tags:"
    git tag | tail -10
    exit 1
fi

# Warning confirmation
echo -e "${RED}WARNING: This will:${NC}"
echo "  1. Delete local tag $TAG"
echo "  2. Delete remote tag $TAG on origin"
echo "  3. Revert the version bump commit"
echo "  4. Delete the GitHub Release (manual step)"
echo
read -p "Are you sure you want to rollback? (yes/N): " -r
if [[ ! $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
    echo "Aborted"
    exit 1
fi
echo

# Get current branch
CURRENT_BRANCH=$(git branch --show-current)

# Delete local tag
echo "🗑️  Deleting local tag $TAG..."
git tag -d "$TAG"
echo -e "${GREEN}✓${NC} Local tag deleted"

# Delete remote tag
echo "🗑️  Deleting remote tag $TAG..."
if git ls-remote --tags origin | grep -q "refs/tags/$TAG"; then
    git push origin ":refs/tags/$TAG"
    echo -e "${GREEN}✓${NC} Remote tag deleted"
else
    echo -e "${YELLOW}⚠${NC}  Remote tag not found (already deleted?)"
fi

# Revert commit if it's the last commit
LAST_COMMIT_MSG=$(git log -1 --pretty=%B)
if [[ "$LAST_COMMIT_MSG" == *"Release $TAG"* ]] || [[ "$LAST_COMMIT_MSG" == *"Release v$VERSION"* ]]; then
    echo "↩️  Reverting last commit..."
    git reset --hard HEAD~1

    # Force push to remote
    read -p "Force push to origin/$CURRENT_BRANCH? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git push origin "$CURRENT_BRANCH" --force
        echo -e "${GREEN}✓${NC} Remote branch updated"
    else
        echo -e "${YELLOW}⚠${NC}  Skipped force push. Remote branch NOT updated."
        echo "You can manually force push with:"
        echo "  git push origin $CURRENT_BRANCH --force"
    fi
else
    echo -e "${YELLOW}⚠${NC}  Last commit is not the release commit"
    echo "Current last commit: $LAST_COMMIT_MSG"
    echo "You may need to manually revert the version bump commit"
fi

echo
echo -e "${GREEN}✅ Rollback completed${NC}"
echo
echo "Manual steps remaining:"
echo "  1. Delete GitHub Release at: https://github.com/albantsrr/ftn-grind/releases/tag/$TAG"
echo "  2. Verify version in frontend/package.json and frontend/src-tauri/tauri.conf.json"
echo "  3. If needed, manually edit version files and commit"
