#!/usr/bin/env bash
set -e

echo "=== Building ClearCut Local macOS DMG Installer Image ==="

ROOT_DIR="$(pwd)"
APP_PATH="$ROOT_DIR/dist/ClearCut Local.app"
DMG_PATH="$ROOT_DIR/dist/ClearCut-Local.dmg"
STAGING_DIR="$ROOT_DIR/dmg_staging_tmp"

# 1. Ensure .app bundle exists
if [ ! -d "$APP_PATH" ]; then
    echo "[+] App bundle not found. Building ClearCut Local.app via ./bundle.sh..."
    ./bundle.sh
fi

# 2. Setup Staging Directory
echo "[+] Preparing DMG staging folder..."
rm -rf "$STAGING_DIR" "$DMG_PATH"
mkdir -p "$STAGING_DIR"

cp -R "$APP_PATH" "$STAGING_DIR/"
ln -s /Applications "$STAGING_DIR/Applications"

# 3. Package DMG Image via hdiutil
echo "[+] Packaging UDZO zlib compressed DMG image ($DMG_PATH)..."
hdiutil create -volname "ClearCut Local" \
               -srcfolder "$STAGING_DIR" \
               -ov -format UDZO \
               "$DMG_PATH"

# 4. Clean Staging Directory
rm -rf "$STAGING_DIR"

# 5. Verify DMG metadata
echo "[+] Verifying DMG image with hdiutil imageinfo..."
hdiutil imageinfo "$DMG_PATH" > /dev/null

echo "=== ClearCut-Local.dmg Built and Verified Successfully! ==="
echo "Output: $DMG_PATH"
