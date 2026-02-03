# Tauri Release Build Troubleshooting

Common issues and solutions for FortiFlow Tauri release builds.

## Build Failures

### Rust Compilation Errors

#### Error: `linker 'link.exe' not found`

**Cause**: Missing Visual Studio C++ Build Tools (Windows only)

**Solution**:
```bash
# Install Visual Studio Build Tools
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Or install via winget
winget install Microsoft.VisualStudio.2022.BuildTools

# Verify installation
rustc --version
```

**Alternative**: Install full Visual Studio Community with C++ Desktop Development workload

#### Error: `error: could not compile 'tauri-runtime'`

**Cause**: Rust toolchain version mismatch or corrupted cache

**Solution**:
```bash
# Update Rust toolchain
rustup update stable

# Clean build cache
cd frontend/src-tauri
cargo clean

# Rebuild
cd ..
npm run tauri:build
```

#### Error: `failed to run custom build command for 'tauri-build'`

**Cause**: Missing system dependencies or corrupted node_modules

**Solution**:
```bash
# Clean everything
cd frontend
rm -rf node_modules dist src-tauri/target
npm install
npm run tauri:build
```

### Frontend Build Errors

#### Error: `TypeScript compilation failed`

**Cause**: Type errors in React code

**Solution**:
```bash
# Run type check
cd frontend
npx tsc --noEmit

# Fix reported errors, then rebuild
npm run tauri:build
```

#### Error: `Module not found: Error: Can't resolve '...'`

**Cause**: Missing dependency or incorrect import path

**Solution**:
```bash
# Reinstall dependencies
cd frontend
rm -rf node_modules package-lock.json
npm install

# Check import paths in error message
# Ensure relative paths are correct
```

### MSI Installer Errors

#### Error: `error creating Windows msi installer: light.exe failed`

**Cause**: Missing WiX Toolset (Windows Installer XML)

**Solution**:
```bash
# Install WiX Toolset v3.x
# Download from: https://wixtoolset.org/releases/

# Or via winget
winget install WiXToolset.WiX

# Restart terminal and rebuild
```

#### Error: `ICE validation failed`

**Cause**: WiX ICE (Internal Consistency Evaluator) validation errors

**Solution**:
Most ICE warnings are non-critical. Ignore them or suppress in tauri.conf.json:

```json
{
  "bundle": {
    "windows": {
      "wix": {
        "skipWebInstall": true
      }
    }
  }
}
```

## GitHub Actions Failures

### Workflow Not Triggering

**Symptoms**: Pushed tag but workflow doesn't start

**Causes**:
1. Workflow file not in `.github/workflows/`
2. Incorrect tag format (must be `v*.*.*`)
3. Workflow file syntax error

**Debug**:
```bash
# Verify workflow file exists
ls -la .github/workflows/release.yml

# Check tag format
git tag --list 'v*'

# Validate workflow YAML syntax
# Use: https://yaml-online-parser.appspot.com/
```

**Fix**:
```bash
# Ensure workflow is committed on main branch
git checkout main
git add .github/workflows/release.yml
git commit -m "Add release workflow"
git push

# Delete and recreate tag
git tag -d v1.2.0
git push origin :refs/tags/v1.2.0
git tag -a v1.2.0 -m "Release v1.2.0"
git push origin v1.2.0
```

### Build Fails on GitHub Actions

#### Error: `npm ERR! code ELIFECYCLE`

**Cause**: Frontend build failed in CI

**Debug**:
- Check Actions logs for specific error
- Common causes: TypeScript errors, missing env vars, dependency conflicts

**Solution**:
```bash
# Test build locally first
cd frontend
npm ci  # Use ci instead of install
npm run build
npm run tauri:build
```

#### Error: `error: target 'x86_64-pc-windows-msvc' not found`

**Cause**: Rust target not installed in CI

**Fix**: Ensure workflow has correct target setup:

```yaml
- name: Install Rust stable
  uses: dtolnay/rust-toolchain@stable
  with:
    targets: x86_64-pc-windows-msvc
```

#### Error: `GITHUB_TOKEN permissions`

**Cause**: Insufficient permissions to create release

**Fix**: Add permissions to workflow:

```yaml
jobs:
  release:
    permissions:
      contents: write  # Required for creating releases
```

### Signing Errors

#### Error: `TAURI_SIGNING_PRIVATE_KEY not set`

**Cause**: GitHub secret not configured

**Solution**:
1. Go to GitHub repo → Settings → Secrets and variables → Actions
2. Add secret: `TAURI_SIGNING_PRIVATE_KEY`
3. Paste private key content (entire file including headers)
4. Re-run workflow

#### Error: `invalid signing key format`

**Cause**: Incorrect key format or corruption

**Solution**:
- Ensure entire key file content is copied (including BEGIN/END lines)
- No extra whitespace or newlines
- Test locally first:

```bash
export TAURI_SIGNING_PRIVATE_KEY="$(cat ~/.tauri/myapp.key)"
cd frontend
npm run tauri:build
```

## Release Upload Issues

### Artifacts Not Uploaded

**Symptoms**: Workflow succeeds but no files in GitHub Release

**Cause**: tauri-action not finding built artifacts

**Debug**:
```yaml
# Add debug step before tauri-action
- name: Debug - List dist folder
  run: |
    ls -R frontend/dist
    ls -R frontend/src-tauri/target/release/bundle
```

**Fix**: Ensure `projectPath: frontend` is set in tauri-action

### latest.json Not Generated

**Symptoms**: Release created but latest.json missing

**Cause**: `includeUpdaterJson: false` or tauri-action version issue

**Fix**:
```yaml
- uses: tauri-apps/tauri-action@v0
  with:
    includeUpdaterJson: true
    updaterJsonKeepUniversal: false
```

### Wrong File Names

**Symptoms**: MSI file has unexpected name

**Cause**: Version or productName mismatch

**Fix**: Verify consistent naming:
- `tauri.conf.json`: `"productName": "FortiFlow"`
- `tauri.conf.json`: `"version": "1.2.0"`
- `package.json`: `"version": "1.2.0"`

Expected output: `FortiFlow_1.2.0_x64_en-US.msi`

## Local Build Issues

### Out of Memory

**Symptoms**: Build crashes with `heap out of memory` or `killed`

**Cause**: Insufficient RAM for Rust compilation

**Solutions**:
```bash
# Increase Node.js memory limit
export NODE_OPTIONS="--max-old-space-size=4096"

# Build with fewer parallel jobs
cd frontend
CARGO_BUILD_JOBS=2 npm run tauri:build
```

### Slow Builds

**Symptoms**: Build takes 10+ minutes locally

**Solutions**:
```bash
# Enable incremental compilation (Rust)
export CARGO_INCREMENTAL=1

# Use faster linker (Windows)
# Add to frontend/src-tauri/.cargo/config.toml:
[target.x86_64-pc-windows-msvc]
rustflags = ["-C", "link-arg=-fuse-ld=lld"]

# Use release build with debug info for faster rebuilds
npm run tauri build -- --debug
```

### Cache Issues

**Symptoms**: Build fails after dependency update

**Solution**:
```bash
# Nuclear option - clean everything
cd frontend
rm -rf node_modules dist src-tauri/target ~/.cargo/registry
npm install
npm run tauri:build
```

## Version Mismatch Issues

### Updater Not Detecting New Version

**Cause**: Version in app vs latest.json

**Debug**:
```bash
# Check built app version
grep '"version"' frontend/src-tauri/tauri.conf.json

# Check latest.json
curl https://github.com/albantsrr/ftn-grind/releases/latest/download/latest.json | jq .version

# Check local app (Windows)
wmic datafile where name="C:\\Program Files\\FortiFlow\\FortiFlow.exe" get Version
```

**Fix**: Ensure versions are consistent before release

### Wrong Version in MSI

**Cause**: Version not synced before build

**Prevention**: Always use prepare-release.sh script which syncs versions

**Manual fix**:
```bash
cd frontend
npm version 1.2.0 --no-git-tag-version
# Then manually edit src-tauri/tauri.conf.json
```

## Testing Checklist

Before releasing, verify:

```bash
# 1. Version is correct
grep version frontend/package.json frontend/src-tauri/tauri.conf.json

# 2. No uncommitted changes
git status

# 3. Build succeeds locally
cd frontend && npm run tauri:build

# 4. MSI installs correctly (test on clean Windows)
# Run: FortiFlow_X.Y.Z_x64_en-US.msi

# 5. App launches and connects to backend
# Test: Open app, login, create routine

# 6. Signing key is valid
# Verify signature in latest.json after GitHub Actions build
```

## Emergency Rollback

If a release is broken and users are affected:

```bash
# 1. Rollback the release
./.claude/skills/tauri-release/scripts/rollback-release.sh v1.2.0

# 2. Delete GitHub Release
# Go to: https://github.com/albantsrr/ftn-grind/releases
# Delete the broken release manually

# 3. Fix the issue
# Make necessary code changes

# 4. Release patch version
./.claude/skills/tauri-release/scripts/prepare-release.sh 1.2.1
```

**Important**: Users on broken version must manually download new installer if updater is broken.

## Getting Help

### Check Logs

**Local build**:
```bash
# Full verbose output
cd frontend
npm run tauri build -- --verbose
```

**GitHub Actions**:
- Go to Actions tab
- Click failed workflow run
- Expand failed step
- Download logs artifact

### Common Log Patterns

**Pattern**: `error: linking with 'link.exe' failed`
→ **Issue**: Missing MSVC toolchain

**Pattern**: `ENOENT: no such file or directory`
→ **Issue**: Missing dependency or file path error

**Pattern**: `panicked at 'called Result::unwrap()'`
→ **Issue**: Rust runtime error, check preceding error

### Resources

- [Tauri Troubleshooting](https://v2.tauri.app/start/troubleshoot/)
- [Tauri Discord](https://discord.com/invite/tauri)
- [GitHub Actions Logs](https://github.com/albantsrr/ftn-grind/actions)
- [Rust Compilation Errors](https://doc.rust-lang.org/error-index.html)
