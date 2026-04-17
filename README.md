# Server Command Dashboard

A native, lightweight, and fully customizable Python desktop dashboard for managing your local server applications (like Jellyfin, Docker containers, system services, and more). 

Built with **PyQt6**, this dashboard provides a sleek, dark-mode native interface that allows you to easily trigger commands without ever having to type them manually.

## ✨ Features

- **Full Command Editor**: Add, Edit, or Delete commands directly from the GUI. Group them into custom collapsible sections.
- **Terminal Integration**: Choose whether a command runs silently in the background or launches a new visible Terminal window (perfect for viewing `journalctl -f` logs or `docker ps`).
- **Automated Sudo Security**: Contains a built-in security sync. Click **Apply Passwordless Sudo Rules** and the dashboard will securely prompt you via `pkexec` to grant passwordless sudo access *only* to the specific commands currently visible in your dashboard (via `/etc/sudoers.d/`).


## 📦 Prerequisites

The application uses **PyQt6** for its native frontend. On Debian/Ubuntu/Linux Mint based systems, it is highly recommended to install PyQt6 via the system package manager:

```bash
sudo apt install python3-pyqt6 -y
```

*(Alternatively, you can install it via pip in a virtual environment using the included `requirements.txt`)*.

## 🚀 Installation & Setup

1. Clone this repository to your machine:
   ```bash
   git clone https://github.com/yourusername/your-repo-name.git
   cd your-repo-name
   ```

2. Generate the Desktop Shortcut:
   ```bash
   ./create_shortcut.sh
   ```
   *Note: If you are on Linux Mint or Ubuntu, you may need to right-click the new icon on your Desktop and select **"Allow Launching"** (or "Mark as Trusted") the first time you use it.*

3. Run the dashboard! You can double-click your new Desktop icon, or launch it manually via terminal:
   ```bash
   python3 dashboard.py
   ```

## 🛠️ Configuration

All your custom commands and sections are saved in `commands.json`. You can edit this file manually! or  Use the **"Manage / Delete"** button within the dashboard UI to safely restructure your sections, rename buttons, rewrite commands, and toggle terminal behaviors.

## 🛡️ Sudo Management

When you add a command that requires `sudo` (e.g., `sudo systemctl restart jellyfin`), you must click the **"Apply Passwordless Sudo Rules"** button on the main screen to sync it. This will prompt you for your password once, and from then on, that specific command can be triggered from the dashboard instantly without a password.

## Ai generated code
This project was generated with the help of Antigravity. I need just a UI to access my jellyfin servers. I usually remote into my system so no web based dashboard. 