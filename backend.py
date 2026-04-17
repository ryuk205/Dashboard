import os
import json
import subprocess
import shutil
import tempfile
import getpass

class DashboardBackend:
    def __init__(self, config_file):
        self.config_file = config_file
        self.config = self.load_config()

    def load_config(self):
        if not os.path.exists(self.config_file):
            default_config = {
              "Native Jellyfin (systemctl)": [
                {"name": "Start Jellyfin", "command": "sudo systemctl start jellyfin", "terminal": False},
                {"name": "Stop Jellyfin", "command": "sudo systemctl stop jellyfin", "terminal": False},
                {"name": "Restart Jellyfin", "command": "sudo systemctl restart jellyfin", "terminal": False},
                {"name": "Check Status (Terminal)", "command": "sudo systemctl status jellyfin", "terminal": True},
                {"name": "View Logs (Terminal)", "command": "sudo journalctl -u jellyfin -f", "terminal": True},
                {"name": "Check Port (Terminal)", "command": "sudo ss -tlnp | grep jellyfin", "terminal": True},
                {"name": "Enable on Boot", "command": "sudo systemctl enable jellyfin", "terminal": False},
                {"name": "Disable on Boot", "command": "sudo systemctl disable jellyfin", "terminal": False}
              ],
              "Jellyfin2 (Docker)": [
                {"name": "Start Container", "command": "docker start jellyfin2", "terminal": False},
                {"name": "Stop Container", "command": "docker stop jellyfin2", "terminal": False},
                {"name": "Restart Container", "command": "docker restart jellyfin2", "terminal": False},
                {"name": "Compose Up (-d)", "command": "cd /home/ank/jellyfin2 && docker compose up -d", "terminal": False},
                {"name": "Compose Down", "command": "cd /home/ank/jellyfin2 && docker compose down", "terminal": False},
                {"name": "Compose Restart", "command": "cd /home/ank/jellyfin2 && docker compose restart", "terminal": False},
                {"name": "Check Status (ps)", "command": "docker ps", "terminal": True},
                {"name": "View Logs (Terminal)", "command": "docker logs -f jellyfin2", "terminal": True}
              ]
            }
            with open(self.config_file, 'w') as f:
                json.dump(default_config, f, indent=4)
            return default_config
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except Exception:
            return {}

    def save_config(self):
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=4)

    def execute_cmd(self, cmd_str, is_terminal):
        if is_terminal:
            term_cmd = f"gnome-terminal -- bash -ic '{cmd_str}; exec bash'"
            try:
                subprocess.Popen(term_cmd, shell=True)
                return True, "Launched in terminal."
            except Exception as e:
                try:
                    term_cmd = f"x-terminal-emulator -e \"bash -ic '{cmd_str}; exec bash'\""
                    subprocess.Popen(term_cmd, shell=True)
                    return True, "Launched in terminal."
                except Exception as e2:
                    return False, f"Terminal Error: {e2}"
        else:
            try:
                subprocess.run(cmd_str, shell=True, check=True)
                return True, f"Command executed successfully:\n{cmd_str}"
            except subprocess.CalledProcessError as e:
                return False, f"Command failed:\n{cmd_str}\n\nError code: {e.returncode}"

    def apply_sudo_rules(self):
        user = getpass.getuser()
        sudo_commands = []
        
        for section, cmds in self.config.items():
            for item in cmds:
                cmd = item.get('command', '').strip()
                if cmd.startswith("sudo "):
                    parts = cmd[5:].strip().split()
                    if parts:
                        binary = parts[0]
                        abs_path = shutil.which(binary)
                        if abs_path:
                            parts[0] = abs_path
                            full_cmd = " ".join(parts)
                            if "|" in full_cmd:
                                full_cmd = full_cmd.split("|")[0].strip()
                            if ">" in full_cmd:
                                full_cmd = full_cmd.split(">")[0].strip()
                            rule = f"{user} ALL=(ALL) NOPASSWD: {full_cmd}"
                            if rule not in sudo_commands:
                                sudo_commands.append(rule)

        if not sudo_commands:
            return False, "No 'sudo' commands found in configuration."

        rules_content = "\n".join(sudo_commands) + "\n"
        try:
            fd, temp_path = tempfile.mkstemp()
            with os.fdopen(fd, 'w') as f:
                f.write(rules_content)
            
            script = f"cat {temp_path} > /etc/sudoers.d/dashboard_nopasswd && chmod 0440 /etc/sudoers.d/dashboard_nopasswd && rm {temp_path}"
            subprocess.run(["pkexec", "bash", "-c", script], check=True)
            return True, rules_content
        except subprocess.CalledProcessError:
            return False, "Permission denied or pkexec was canceled."
        except Exception as e:
            return False, f"An error occurred:\n{str(e)}"
