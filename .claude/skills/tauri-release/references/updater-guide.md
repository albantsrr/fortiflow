# Tauri Auto-Updater Guide

Complete guide to FortiFlow's auto-update system using Tauri's built-in updater.

## How It Works

### Update Flow

1. **App Launch**: Tauri app checks endpoint for updates on startup
2. **Version Comparison**: Compares local version with latest.json version
3. **User Prompt**: Shows dialog if newer version available
4. **Download**: Downloads signed update bundle in background
5. **Signature Verification**: Validates signature against pubkey
6. **Install**: Prompts user to install and restart

### Update Endpoint

Configured in `frontend/src-tauri/tauri.conf.json`:

```json
{
  "plugins": {
    "updater": {
      "active": true,
      "endpoints": [
        "https://github.com/albantsrr/ftn-grind/releases/latest/download/latest.json"
      ],
      "dialog": true,
      "pubkey": "dW50cnVzdGVkIGNvbW1lbnQ6IG1pbmlzaWduIHB1YmxpYyBrZXk6IDRGRjdDNDhCNkU3RjU4RgpSV1NQOWVlMlNIei9CQ2ZuU01VaC9Ed1RzMGkvWU91aHBIWFd4YjdzS3NocS8zZTlMNmpjV3dGNAo="
    }
  }
}
```

## latest.json Format

The GitHub Actions workflow automatically generates this file:

```json
{
  "version": "1.2.0",
  "notes": "Release notes here",
  "pub_date": "2024-01-15T10:30:00Z",
  "platforms": {
    "windows-x86_64": {
      "signature": "base64-encoded-signature",
      "url": "https://github.com/albantsrr/ftn-grind/releases/download/v1.2.0/FortiFlow_1.2.0_x64_en-US.msi.zip"
    }
  }
}
```

### Key Fields

- **version**: Semantic version (X.Y.Z)
- **notes**: Release notes shown to user
- **pub_date**: ISO 8601 timestamp
- **platforms.windows-x86_64.signature**: Cryptographic signature for verification
- **platforms.windows-x86_64.url**: Direct download URL for update bundle

## Signing Keys

### Current Setup

FortiFlow uses **Tauri's built-in signing** without a Windows code signing certificate.

**Pubkey** (in tauri.conf.json):
```
dW50cnVzdGVkIGNvbW1lbnQ6IG1pbmlzaWduIHB1YmxpYyBrZXk6IDRGRjdDNDhCNkU3RjU4RgpSV1NQOWVlMlNIei9CQ2ZuU01VaC9Ed1RzMGkvWU91aHBIWFd4YjdzS3NocS8zZTlMNmpjV3dGNAo=
```

**Private key** (GitHub Secret):
- Stored as `TAURI_SIGNING_PRIVATE_KEY` in GitHub repository secrets
- Used by GitHub Actions to sign releases
- Never committed to repository

### Generating New Keys

If you need to regenerate keys:

```bash
# Install Tauri CLI
npm install -g @tauri-apps/cli

# Generate new keypair
tauri signer generate -w ~/.tauri/myapp.key

# Output:
# - Private key: ~/.tauri/myapp.key
# - Public key: printed to console
```

**Important**: After generating new keys:
1. Update `pubkey` in tauri.conf.json
2. Update `TAURI_SIGNING_PRIVATE_KEY` GitHub secret
3. All previous app versions won't accept updates (users must reinstall)

## Testing Updates Locally

### 1. Setup Local Update Server

Create a test latest.json:

```json
{
  "version": "99.0.0",
  "notes": "Test update",
  "pub_date": "2024-01-15T10:00:00Z",
  "platforms": {
    "windows-x86_64": {
      "signature": "",
      "url": "http://localhost:8000/test-update.msi.zip"
    }
  }
}
```

### 2. Serve Locally

```bash
# In a directory with latest.json
python -m http.server 8000
```

### 3. Update Endpoint

Temporarily change endpoint in tauri.conf.json:

```json
"endpoints": [
  "http://localhost:8000/latest.json"
]
```

### 4. Build and Test

```bash
cd frontend
npm run tauri:build
```

Run the built app - it should detect the "99.0.0" update.

## Troubleshooting Updates

### Update Not Detected

**Symptoms**: App doesn't prompt for available update

**Causes**:
- Version in latest.json ≤ current app version
- Endpoint unreachable (check network)
- JSON format invalid

**Debug**:
```bash
# Check endpoint accessibility
curl https://github.com/albantsrr/ftn-grind/releases/latest/download/latest.json

# Validate JSON
cat latest.json | jq .
```

### Signature Verification Failed

**Symptoms**: Update download succeeds but fails to install

**Causes**:
- Pubkey mismatch (wrong key in tauri.conf.json)
- Signature generated with different private key
- Corrupted download

**Fix**:
- Verify pubkey matches the private key used for signing
- Re-sign and re-upload release

### Download Fails

**Symptoms**: Update detected but download fails

**Causes**:
- URL in latest.json incorrect or inaccessible
- GitHub release not published (still draft)
- Network connectivity issues

**Debug**:
```bash
# Test direct download
curl -I https://github.com/albantsrr/ftn-grind/releases/download/v1.2.0/FortiFlow_1.2.0_x64_en-US.msi.zip
```

## Best Practices

### Version Numbering

Use semantic versioning strictly:
- **Major**: Breaking changes (1.0.0 → 2.0.0)
- **Minor**: New features (1.0.0 → 1.1.0)
- **Patch**: Bug fixes (1.0.0 → 1.0.1)

### Release Notes

Keep release notes user-friendly:
- Focus on user-facing changes
- Avoid technical jargon
- Group by: Features, Bug Fixes, Improvements

### Testing

Before releasing:
1. Test install on clean Windows machine
2. Test update from previous version
3. Verify all features work post-update
4. Check updater detects new version

### Rollback Strategy

If a release has critical bugs:
1. Use rollback script to delete tag/release
2. Fix bugs
3. Release new patch version (e.g., 1.2.1)

**Never** re-use version numbers - updater caches versions.

## Security Considerations

### Signature Verification

- **Always** keep private key secure (GitHub Secrets only)
- **Never** commit private key to repository
- **Rotate** keys if compromised (requires all users to reinstall)

### HTTPS Only

- **Always** use HTTPS endpoints
- GitHub Releases uses HTTPS by default
- Prevents man-in-the-middle attacks

### Update Endpoints

- Use GitHub Releases for reliability
- Avoid self-hosted unless you have high availability infrastructure
- Consider CDN for faster global downloads

## Advanced Configuration

### Silent Updates

To update without user dialog:

```json
{
  "updater": {
    "dialog": false
  }
}
```

Handle updates programmatically in frontend code.

### Custom Update Check Interval

By default, updates check on app launch. For periodic checks:

```typescript
import { check } from '@tauri-apps/plugin-updater';

// Check every hour
setInterval(async () => {
  const update = await check();
  if (update?.available) {
    await update.downloadAndInstall();
  }
}, 3600000);
```

### Multiple Endpoints

Fallback to secondary endpoint if primary fails:

```json
{
  "endpoints": [
    "https://github.com/albantsrr/ftn-grind/releases/latest/download/latest.json",
    "https://backup-cdn.example.com/latest.json"
  ]
}
```

## References

- [Tauri Updater Plugin Docs](https://v2.tauri.app/plugin/updater/)
- [tauri-action GitHub Action](https://github.com/tauri-apps/tauri-action)
- [Semantic Versioning](https://semver.org/)
