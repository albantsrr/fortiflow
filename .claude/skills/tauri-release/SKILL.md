---
name: tauri-release
description: Build and release FortiFlow Tauri desktop application with automated GitHub Actions workflow. Use when creating new app versions, deploying desktop updates, managing releases, configuring auto-updater, troubleshooting build failures, or rolling back broken releases. Handles version bumping, git tagging, Windows MSI/EXE builds, signature generation, and GitHub Release publishing with auto-update support.
---

# Tauri Release

Build, sign, and distribute FortiFlow desktop application releases with automated version management and auto-updater support.

## Quick Start

### Create New Release

```bash
# Prepare and release version 1.2.0
./.claude/skills/tauri-release/scripts/prepare-release.sh 1.2.0
```

This automatically:
- Updates version in package.json and tauri.conf.json
- Creates commit and git tag
- Pushes to GitHub (triggers build workflow)
- GitHub Actions builds Windows MSI/EXE
- Publishes GitHub Release with auto-updater JSON

### Rollback Broken Release

```bash
# List recent tags
git tag | tail -5

# Rollback specific version
./.claude/skills/tauri-release/scripts/rollback-release.sh v1.2.0
```

## Release Workflow

### 1. Pre-Release Checklist

Verify before releasing:

```bash
# Working directory clean
git status

# On main branch
git branch --show-current

# All changes committed and pushed
git pull

# Version number is valid semver (X.Y.Z)
# Follows semantic versioning:
#   - Major: Breaking changes (1.0.0 → 2.0.0)
#   - Minor: New features (1.0.0 → 1.1.0)
#   - Patch: Bug fixes (1.0.0 → 1.0.1)
```

### 2. Prepare Release

Run prepare script with new version:

```bash
./.claude/skills/tauri-release/scripts/prepare-release.sh 1.2.0
```

**Script actions:**
1. Validates version format and git status
2. Updates `frontend/package.json` version
3. Updates `frontend/src-tauri/tauri.conf.json` version
4. Shows diff for review
5. Creates commit: `chore: Release v1.2.0`
6. Creates tag: `v1.2.0`
7. Pushes commit and tag to origin

**Interactive prompts:**
- Confirm version file changes before commit
- Confirm push to remote (triggers build)

### 3. GitHub Actions Build

Tag push triggers `.github/workflows/release.yml`:

1. **Setup**: Checkout code, install Node.js + Rust + dependencies
2. **Build**: Run `npm run build` then `npm run tauri:build`
3. **Sign**: Generate signatures using `TAURI_SIGNING_PRIVATE_KEY` secret
4. **Package**: Create MSI installer and EXE portable
5. **Upload**: Publish artifacts to GitHub Release
6. **Updater**: Generate `latest.json` for auto-update endpoint

**Expected artifacts:**
- `FortiFlow_X.Y.Z_x64_en-US.msi` - Windows installer
- `FortiFlow_X.Y.Z_x64_en-US.msi.zip` - Signed update bundle
- `FortiFlow_X.Y.Z_x64-setup.exe` - Portable executable
- `latest.json` - Auto-updater manifest

### 4. Verify Release

Monitor and verify:

```bash
# Check GitHub Actions status
# https://github.com/albantsrr/ftn-grind/actions

# Verify release published
# https://github.com/albantsrr/ftn-grind/releases

# Test auto-updater JSON
curl https://github.com/albantsrr/ftn-grind/releases/latest/download/latest.json
```

**Manual testing:**
1. Download MSI installer
2. Install on clean Windows machine
3. Launch app and verify functionality
4. Test auto-updater detects new version (if updating from previous version)

### 5. Post-Release

Update release notes on GitHub:
1. Go to release page
2. Edit release description
3. Add user-facing changelog (features, fixes, improvements)

## First-Time Setup

If GitHub Actions workflow not configured:

### 1. Copy Workflow Template

```bash
# Ensure directory exists
mkdir -p .github/workflows

# Copy template
cp .claude/skills/tauri-release/assets/release.yml .github/workflows/release.yml

# Commit workflow
git add .github/workflows/release.yml
git commit -m "feat: Add Tauri release workflow"
git push
```

### 2. Configure GitHub Secrets

Required secrets (Repository Settings → Secrets and variables → Actions):

**TAURI_SIGNING_PRIVATE_KEY** (required):
- Private key for signing releases
- Already generated for FortiFlow (check secure storage)
- Format: Full content of private key file including headers
- Public key already configured in `tauri.conf.json`

**TAURI_SIGNING_PRIVATE_KEY_PASSWORD** (optional):
- Only if private key is password-protected
- FortiFlow uses unprotected key (leave blank)

**GITHUB_TOKEN**:
- Automatically provided by GitHub Actions
- No manual configuration needed
- Requires `contents: write` permission (already in workflow)

### 3. Generate New Signing Keys (Optional)

Only if regenerating keys:

```bash
# Install Tauri CLI globally
npm install -g @tauri-apps/cli

# Generate new keypair
tauri signer generate -w ~/.tauri/fortiflow.key

# Output shows public key - copy to tauri.conf.json
# Private key saved to ~/.tauri/fortiflow.key - add to GitHub Secrets
```

**Warning**: Changing keys invalidates all previous releases for auto-updates.

## Rollback Procedure

If release has critical bugs or build issues:

### 1. Delete Release

```bash
# Rollback tag and commit
./.claude/skills/tauri-release/scripts/rollback-release.sh v1.2.0
```

Script actions:
- Deletes local tag
- Deletes remote tag on origin
- Reverts version bump commit
- Force pushes to remote (prompts for confirmation)

### 2. Delete GitHub Release

Manual step required:
1. Go to https://github.com/albantsrr/ftn-grind/releases
2. Find the broken release
3. Click "Delete release"
4. Confirm deletion

### 3. Fix and Re-Release

```bash
# Fix the issues
git add .
git commit -m "fix: Critical bug in feature X"

# Release as patch version (never reuse version numbers)
./.claude/skills/tauri-release/scripts/prepare-release.sh 1.2.1
```

**Important**: Never re-use version numbers. Auto-updater caches versions.

## Common Tasks

### Update Release Notes

Edit after release published:

```bash
# Go to GitHub Release page
# Click "Edit release"
# Update description with user-facing changelog

# Template:
## What's New in vX.Y.Z

### Features
- Added feature X
- Improved feature Y

### Bug Fixes
- Fixed issue Z
- Resolved crash in W

### Installation
Download the installer below for your platform.
```

### Check Current Version

```bash
# package.json
grep '"version"' frontend/package.json

# tauri.conf.json
grep '"version"' frontend/src-tauri/tauri.conf.json

# Should match - if not, run prepare-release.sh to sync
```

### Test Build Locally

Before releasing, test build succeeds:

```bash
cd frontend
npm run tauri:build

# Output in: src-tauri/target/release/bundle/
# Test the MSI installer
```

### Monitor Auto-Updates

Verify users can update:

```bash
# Check latest.json endpoint
curl -s https://github.com/albantsrr/ftn-grind/releases/latest/download/latest.json | jq .

# Should show:
# - version: Latest released version
# - platforms.windows-x86_64.url: Download link
# - platforms.windows-x86_64.signature: Signature string
```

## Troubleshooting

### Build Failures

For common build errors and solutions, see [references/troubleshooting.md](references/troubleshooting.md):
- Rust compilation errors
- MSI installer errors
- GitHub Actions failures
- Signing errors
- Version mismatch issues

### Auto-Updater Issues

For updater configuration and debugging, see [references/updater-guide.md](references/updater-guide.md):
- How update mechanism works
- Testing updates locally
- Signature verification
- Endpoint configuration

### Script Errors

**prepare-release.sh fails**:
- Check git working directory is clean
- Verify on main branch or confirm when prompted
- Ensure version format is valid (X.Y.Z)
- Check tag doesn't already exist

**rollback-release.sh fails**:
- Verify tag exists: `git tag | grep vX.Y.Z`
- Check you have permission to force push
- May need to manually delete GitHub Release

## Resources

### Scripts

- **prepare-release.sh** - Complete release workflow (version bump + commit + tag + push)
- **rollback-release.sh** - Undo release (delete tag + revert commit)

Both scripts include validation, confirmation prompts, and detailed output.

### Assets

- **release.yml** - GitHub Actions workflow template for automated builds
  - Copy to `.github/workflows/release.yml` for first-time setup
  - Pre-configured for Windows MSI/EXE builds with auto-updater

### References

- **updater-guide.md** - Complete auto-updater documentation
  - Update mechanism explanation
  - latest.json format and generation
  - Signing key management
  - Local testing procedures
  - Security best practices

- **troubleshooting.md** - Build issue solutions
  - Rust compilation errors
  - GitHub Actions failures
  - MSI installer problems
  - Version sync issues
  - Emergency rollback procedures

## Version Management

### Semantic Versioning

Follow semver strictly:

**Major (X.0.0)**: Breaking changes
- New architecture
- Removed features
- Incompatible API changes

**Minor (x.Y.0)**: New features
- Added functionality
- Enhanced existing features
- Backward compatible

**Patch (x.y.Z)**: Bug fixes
- Bug fixes only
- Security patches
- Performance improvements

**Examples**:
- `1.0.0` → `1.1.0` - Added community features
- `1.1.0` → `1.1.1` - Fixed timer bug
- `1.1.1` → `2.0.0` - Complete UI redesign

### Version Sync

Always keep synchronized:
- `frontend/package.json` version field
- `frontend/src-tauri/tauri.conf.json` version field

**Never manually edit** - use `prepare-release.sh` to ensure sync.

## Security Notes

- Keep `TAURI_SIGNING_PRIVATE_KEY` secure (GitHub Secrets only)
- Never commit private key to repository
- Use HTTPS endpoints only (GitHub Releases default)
- Rotate keys if compromised (requires user reinstall)
- Review workflow logs for sensitive data before public release
