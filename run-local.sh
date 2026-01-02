#!/bin/bash

# Codebuff IDE Local Development Runner
# This script runs the IDE directly without Flatpak for development/testing

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check dependencies
echo "Checking dependencies..."

check_python_module() {
    python3 -c "import gi; gi.require_version('$1', '$2')" 2>/dev/null
    return $?
}

MISSING_DEPS=""

if ! check_python_module "Gtk" "4.0"; then
    MISSING_DEPS="$MISSING_DEPS python3-gi gtk4"
fi

if ! check_python_module "Adw" "1"; then
    MISSING_DEPS="$MISSING_DEPS libadwaita-1-dev"
fi

if ! check_python_module "GtkSource" "5"; then
    MISSING_DEPS="$MISSING_DEPS libgtksourceview-5-dev gir1.2-gtksource-5"
fi

if ! check_python_module "Vte" "3.91"; then
    MISSING_DEPS="$MISSING_DEPS libvte-2.91-gtk4-dev gir1.2-vte-3.91"
fi

if [ -n "$MISSING_DEPS" ]; then
    echo "Missing dependencies detected."
    echo "Install them with:"
    echo "  sudo apt install$MISSING_DEPS python3-gi-cairo gir1.2-adw-1"
    echo ""
    echo "Or on Fedora:"
    echo "  sudo dnf install python3-gobject gtk4 libadwaita vte291-gtk4 gtksourceview5"
    exit 1
fi

# Compile GSettings schema
echo "Compiling GSettings schema..."
mkdir -p "$SCRIPT_DIR/.local/share/glib-2.0/schemas"
cp "$SCRIPT_DIR/data/net.bloupla.codebuffide.gschema.xml" "$SCRIPT_DIR/.local/share/glib-2.0/schemas/"
glib-compile-schemas "$SCRIPT_DIR/.local/share/glib-2.0/schemas/"

# Compile GResource
echo "Compiling resources..."
mkdir -p "$SCRIPT_DIR/.local/share/codebuff-ide"
glib-compile-resources --sourcedir="$SCRIPT_DIR/src" \
    --target="$SCRIPT_DIR/.local/share/codebuff-ide/codebuff-ide.gresource" \
    "$SCRIPT_DIR/src/codebuff-ide.gresource.xml"

# Set environment variables
export GSETTINGS_SCHEMA_DIR="$SCRIPT_DIR/.local/share/glib-2.0/schemas"
export XDG_DATA_DIRS="$SCRIPT_DIR/.local/share:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}"

# Run the application
echo "Starting Codebuff IDE..."
exec python3 - "$@" << 'EOF'
import os
import sys
import signal

signal.signal(signal.SIGINT, signal.SIG_DFL)

script_dir = os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else os.getcwd()
sys.path.insert(0, os.path.join(script_dir, 'src'))

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
gi.require_version('GtkSource', '5')
gi.require_version('Vte', '3.91')

from gi.repository import Gio

resource_path = os.path.join(script_dir, '.local/share/codebuff-ide/codebuff-ide.gresource')
if os.path.exists(resource_path):
    resource = Gio.Resource.load(resource_path)
    resource._register()

from application import CodebuffIdeApplication

app = CodebuffIdeApplication(version='0.1.0-dev')
sys.exit(app.run(sys.argv))
EOF
