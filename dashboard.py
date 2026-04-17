import os
import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QScrollArea, QGridLayout, QGroupBox,
    QDialog, QLineEdit, QCheckBox, QMessageBox, QTreeWidget, QTreeWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt
from backend import DashboardBackend

# A sleek dark stylesheet for PyQt6
DARK_STYLESHEET = """
QMainWindow {
    background-color: #1e1e1e;
}
QWidget {
    color: #cccccc;
    font-family: 'Helvetica';
    font-size: 14px;
}
QScrollArea, QScrollArea > QWidget > QWidget {
    background-color: #1e1e1e;
    border: none;
}
QGroupBox {
    border: 1px solid #333333;
    border-radius: 6px;
    margin-top: 15px;
    background-color: #252526;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px 0 5px;
    color: #ffffff;
    font-weight: bold;
}
QPushButton {
    background-color: #333333;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 10px;
}
QPushButton:hover {
    background-color: #444444;
}
QPushButton:pressed {
    background-color: #555555;
}
QPushButton#AccentButton {
    background-color: #2b5797;
    font-weight: bold;
}
QPushButton#AccentButton:hover {
    background-color: #366bba;
}
QLineEdit {
    background-color: #333333;
    border: 1px solid #444444;
    border-radius: 4px;
    padding: 8px;
    color: #ffffff;
}
QTreeWidget {
    background-color: #252526;
    border: 1px solid #444444;
}
QHeaderView::section {
    background-color: #333333;
    color: #ffffff;
    padding: 5px;
    border: 1px solid #444444;
}
"""

class CommandEditorDialog(QDialog):
    def __init__(self, backend, parent=None, original_sec=None, original_idx=None):
        super().__init__(parent)
        self.backend = backend
        self.original_sec = original_sec
        self.original_idx = original_idx
        
        mode = "Edit Command" if original_idx is not None else "Add New Command"
        if original_sec and original_idx is None:
            mode = "Rename Section"
            
        self.setWindowTitle(mode)
        self.setFixedSize(450, 300)
        self.setStyleSheet(DARK_STYLESHEET)
        
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("Section Name:"))
        self.section_input = QLineEdit()
        layout.addWidget(self.section_input)
        
        self.is_section_rename = (original_sec is not None and original_idx is None)
        
        if not self.is_section_rename:
            layout.addWidget(QLabel("Button Name:"))
            self.name_input = QLineEdit()
            layout.addWidget(self.name_input)
            
            layout.addWidget(QLabel("Command (e.g. sudo systemctl restart nginx):"))
            self.cmd_input = QLineEdit()
            layout.addWidget(self.cmd_input)
            
            self.term_checkbox = QCheckBox("Run in new Terminal window?")
            layout.addWidget(self.term_checkbox)
        
        save_btn = QPushButton("Save")
        save_btn.setObjectName("AccentButton")
        save_btn.clicked.connect(self.save)
        layout.addWidget(save_btn)
        
        if original_sec:
            self.section_input.setText(original_sec)
        
        if original_idx is not None:
            cmd_data = self.backend.config[original_sec][original_idx]
            self.name_input.setText(cmd_data['name'])
            self.cmd_input.setText(cmd_data['command'])
            self.term_checkbox.setChecked(cmd_data.get('terminal', False))
        
    def save(self):
        sec = self.section_input.text().strip()
        if not sec:
            QMessageBox.critical(self, "Error", "Section Name is required.")
            return
            
        if self.is_section_rename:
            if sec != self.original_sec:
                if sec in self.backend.config:
                    self.backend.config[sec].extend(self.backend.config[self.original_sec])
                else:
                    self.backend.config[sec] = self.backend.config[self.original_sec]
                del self.backend.config[self.original_sec]
                self.backend.save_config()
            self.accept()
            return
            
        name = self.name_input.text().strip()
        cmd = self.cmd_input.text().strip()
        term = self.term_checkbox.isChecked()
        
        if not name or not cmd:
            QMessageBox.critical(self, "Error", "All fields are required.")
            return
            
        cmd_data = {
            "name": name,
            "command": cmd,
            "terminal": term
        }
        
        if self.original_idx is not None:
            if sec == self.original_sec:
                self.backend.config[sec][self.original_idx] = cmd_data
            else:
                del self.backend.config[self.original_sec][self.original_idx]
                if not self.backend.config[self.original_sec]:
                    del self.backend.config[self.original_sec]
                if sec not in self.backend.config:
                    self.backend.config[sec] = []
                self.backend.config[sec].append(cmd_data)
        else:
            if sec not in self.backend.config:
                self.backend.config[sec] = []
            self.backend.config[sec].append(cmd_data)
            
        self.backend.save_config()
        self.accept()


class ManageCommandsDialog(QDialog):
    def __init__(self, backend, parent=None):
        super().__init__(parent)
        self.backend = backend
        self.setWindowTitle("Manage Commands")
        self.resize(700, 450)
        self.setStyleSheet(DARK_STYLESHEET)
        
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Select a Section or Command to Edit/Delete:"))
        
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Name / Section", "Command"])
        self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.tree)
        
        self.populate_tree()
        
        btn_layout = QHBoxLayout()
        
        edit_btn = QPushButton("Edit Selected")
        edit_btn.clicked.connect(self.edit_selected)
        btn_layout.addWidget(edit_btn)
        
        del_btn = QPushButton("Delete Selected")
        del_btn.setObjectName("AccentButton")
        del_btn.clicked.connect(self.delete_selected)
        btn_layout.addWidget(del_btn)
        
        layout.addLayout(btn_layout)
        
    def populate_tree(self):
        self.tree.clear()
        for sec, cmds in self.backend.config.items():
            sec_item = QTreeWidgetItem([f"📂 {sec}", ""])
            sec_item.setData(0, Qt.ItemDataRole.UserRole, ("section", sec, None))
            self.tree.addTopLevelItem(sec_item)
            
            for i, cmd_obj in enumerate(cmds):
                cmd_item = QTreeWidgetItem([cmd_obj['name'], cmd_obj['command']])
                cmd_item.setData(0, Qt.ItemDataRole.UserRole, ("command", sec, i))
                sec_item.addChild(cmd_item)
                
            sec_item.setExpanded(True)
                
    def delete_selected(self):
        selected = self.tree.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Warning", "Nothing selected.")
            return
            
        item = selected[0]
        item_type, sec, idx = item.data(0, Qt.ItemDataRole.UserRole)
        
        if item_type == "section":
            reply = QMessageBox.question(self, "Confirm", f"Delete the entire section '{sec}' and ALL its commands?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                del self.backend.config[sec]
                self.backend.save_config()
                self.populate_tree()
                QMessageBox.information(self, "Deleted", f"Section '{sec}' deleted.\n\nClick 'Apply Passwordless Sudo Rules' if any sudo commands were removed.")
        else:
            cmd_name = self.backend.config[sec][idx]['name']
            reply = QMessageBox.question(self, "Confirm", f"Delete '{cmd_name}'?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                del self.backend.config[sec][idx]
                if not self.backend.config[sec]:
                    del self.backend.config[sec]
                self.backend.save_config()
                self.populate_tree()
                QMessageBox.information(self, "Deleted", f"'{cmd_name}' has been deleted.\n\nClick 'Apply Passwordless Sudo Rules' if it was a sudo command.")

    def edit_selected(self):
        selected = self.tree.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Warning", "Nothing selected.")
            return
            
        item = selected[0]
        item_type, sec, idx = item.data(0, Qt.ItemDataRole.UserRole)
        
        if item_type == "section":
            dlg = CommandEditorDialog(self.backend, self, original_sec=sec)
            if dlg.exec():
                self.populate_tree()
        else:
            dlg = CommandEditorDialog(self.backend, self, original_sec=sec, original_idx=idx)
            if dlg.exec():
                self.populate_tree()


class DashboardWindow(QMainWindow):
    def __init__(self, backend):
        super().__init__()
        self.backend = backend
        self.setWindowTitle("Command Dashboard (PyQt6 Native)")
        self.resize(900, 750)
        self.setStyleSheet(DARK_STYLESHEET)
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        
        self.create_toolbar()
        
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.main_layout.addWidget(self.scroll_area)
        
        self.scroll_content = QWidget()
        self.scroll_layout = QGridLayout(self.scroll_content)
        self.scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll_area.setWidget(self.scroll_content)
        
        self.render_buttons()
        
    def create_toolbar(self):
        toolbar = QWidget()
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(0,0,0,0)
        
        add_btn = QPushButton("+ Add Command")
        add_btn.setObjectName("AccentButton")
        add_btn.clicked.connect(self.open_add_dialog)
        tb_layout.addWidget(add_btn)
        
        manage_btn = QPushButton("Manage / Delete")
        manage_btn.clicked.connect(self.open_manage_dialog)
        tb_layout.addWidget(manage_btn)
        
        tb_layout.addStretch()
        
        sudo_btn = QPushButton("Apply Passwordless Sudo Rules")
        sudo_btn.clicked.connect(self.apply_sudo_rules)
        tb_layout.addWidget(sudo_btn)
        
        self.main_layout.addWidget(toolbar)

    def render_buttons(self):
        while self.scroll_layout.count():
            child = self.scroll_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
                
        row = 0
        col = 0
        
        for sec_name, cmds in self.backend.config.items():
            group = QGroupBox(sec_name)
            group_layout = QVBoxLayout(group)
            
            for cmd_obj in cmds:
                btn = QPushButton(cmd_obj['name'])
                btn.clicked.connect(lambda checked, c=cmd_obj: self.run_command(c))
                group_layout.addWidget(btn)
                
            self.scroll_layout.addWidget(group, row, col)
            
            col += 1
            if col > 1:
                col = 0
                row += 1

    def run_command(self, cmd_obj):
        success, msg = self.backend.execute_cmd(cmd_obj['command'], cmd_obj.get('terminal', False))
        if not success:
            QMessageBox.critical(self, "Error", msg)
        else:
            if not cmd_obj.get('terminal', False):
                QMessageBox.information(self, "Success", msg)

    def open_add_dialog(self):
        dlg = CommandEditorDialog(self.backend, self)
        if dlg.exec():
            self.render_buttons()
            
    def open_manage_dialog(self):
        dlg = ManageCommandsDialog(self.backend, self)
        dlg.exec()
        self.render_buttons()
        
    def apply_sudo_rules(self):
        success, msg = self.backend.apply_sudo_rules()
        if success:
            QMessageBox.information(self, "Success", "Passwordless Sudo rules applied successfully!\n\nRules synced:\n" + msg + "\n\nAny deleted 'sudo' commands have had their permissions securely revoked.")
        else:
            QMessageBox.warning(self, "Result", msg)

def main():
    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "commands.json")
    backend = DashboardBackend(config_path)
    
    app = QApplication(sys.argv)
    window = DashboardWindow(backend)
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
