#!/bin/bash

# Codebuff IDE Flatpak Build Script

set -e

echo "=== Codebuff IDE Flatpak Builder ==="

# Check for flatpak-builder
if ! command -v flatpak-builder &> /dev/null; then
    echo "Error: flatpak-builder is not installed."
    echo "Install it with: sudo apt install flatpak-builder"
    exit 1
fi

# Install required runtimes
echo "Installing GNOME SDK and Platform (this may take a while)..."
flatpak install -y flathub org.gnome.Sdk//49 org.gnome.Platform//49 || {
    echo "Error: Failed to install GNOME SDK 49."
    echo "Please install manually with:"
    echo "  flatpak install flathub org.gnome.Sdk//49 org.gnome.Platform//49"
    exit 1
}

# Clean previous builds and cache
echo "Cleaning previous builds and cache..."
rm -rf _build _repo .flatpak-builder

# Build the application
echo "Building Codebuff IDE..."
flatpak-builder --force-clean _build net.bloupla.codebuffide.json

# Create repository
echo "Creating repository..."
flatpak-builder --repo=_repo --force-clean _build net.bloupla.codebuffide.json

# Uninstall previous version if exists
echo "Removing previous installation..."
flatpak uninstall -y net.bloupla.codebuffide 2>/dev/null || true

# Install locally
echo "Installing locally..."
flatpak remote-add --no-gpg-verify --if-not-exists codebuff-ide-repo _repo
flatpak install -y --reinstall codebuff-ide-repo net.bloupla.codebuffide

echo ""
echo "=== Build Complete ==="
echo "Run with: flatpak run net.bloupla.codebuffide"
