#!/bin/bash

# Get the absolute path of the directory where this script is located
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

DESKTOP_FILE="$HOME/Desktop/Jellyfin_Dashboard.desktop"

echo "Creating desktop shortcut at $DESKTOP_FILE..."

# Write the .desktop file dynamically using the correct path
cat > "$DESKTOP_FILE" <<EOL
[Desktop Entry]
Version=1.0
Name=Dashboard
Comment=Remote Control for Servers
Exec=/usr/bin/python3 $DIR/dashboard.py
Icon=$DIR/icon.svg
Terminal=false
Type=Application
Categories=Utility;
EOL

# Make it executable
chmod +x "$DESKTOP_FILE"

echo "Shortcut created successfully!"
echo "Note: If you are on Linux Mint or Ubuntu, you may need to right-click the icon on your Desktop and select 'Allow Launching' (or 'Mark as Trusted')."
