"""
Sync Screen - Backup and restore with email option
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QLineEdit, QCheckBox, QFileDialog, QMessageBox,
    QTextEdit, QScrollArea
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from datetime import datetime
import os

from sync.export_manager import ExportManager
from sync.import_manager import ImportManager
from sync.encryption import EncryptionManager
from config.settings import BACKUP_DIR


class SyncScreen(QWidget):
    """Screen for backup and sync"""
    
    def __init__(self):
        super().__init__()
        self.export_mgr = ExportManager()
        self.import_mgr = ImportManager()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = self._create_header()
        layout.addWidget(header)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(40, 30, 40, 30)
        content_layout.setSpacing(30)
        
        # Export section
        export_section = self._create_export_section()
        content_layout.addWidget(export_section)
        
        # Import section
        import_section = self._create_import_section()
        content_layout.addWidget(import_section)
        
        # Tips section (simpler than email config)
        tips_section = self._create_email_section()
        content_layout.addWidget(tips_section)
        
        content_layout.addStretch()
        
        scroll.setWidget(content)
        layout.addWidget(scroll)
    
    def _create_header(self):
        """Create header"""
        header = QFrame()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(40, 30, 40, 30)
        
        title = QLabel("🔄 Backup & Sync")
        title.setObjectName("title")
        header_layout.addWidget(title)
        
        subtitle = QLabel("Export and import your habit data")
        subtitle.setObjectName("subtitle")
        header_layout.addWidget(subtitle)
        
        header_layout.addStretch()
        
        return header
    
    def _create_export_section(self):
        """Create export/backup section"""
        section = QFrame()
        section.setObjectName("card")
        layout = QVBoxLayout(section)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("📤 Export Backup")
        title.setObjectName("subtitle")
        layout.addWidget(title)
        
        description = QLabel(
            "Create a backup of all your habits and completion history.\n"
            "Save it to a file, then you can email it or upload to cloud storage."
        )
        description.setObjectName("muted")
        description.setWordWrap(True)
        layout.addWidget(description)
        
        # Encryption option
        self.encrypt_checkbox = QCheckBox("🔒 Encrypt backup with password (recommended)")
        self.encrypt_checkbox.setChecked(True)
        self.encrypt_checkbox.toggled.connect(self.on_encrypt_toggled)
        layout.addWidget(self.encrypt_checkbox)
        
        # Password input
        self.export_password_frame = QFrame()
        password_layout = QHBoxLayout(self.export_password_frame)
        password_layout.setContentsMargins(20, 0, 0, 0)
        
        password_layout.addWidget(QLabel("Password:"))
        self.export_password_input = QLineEdit()
        self.export_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.export_password_input.setPlaceholderText("Enter a strong password")
        self.export_password_input.setFixedWidth(300)
        password_layout.addWidget(self.export_password_input)
        password_layout.addStretch()
        
        layout.addWidget(self.export_password_frame)
        
        # Export buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(15)
        
        # Save to file
        save_btn = QPushButton("💾 Save Backup File")
        save_btn.setObjectName("primary_button")
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self.export_to_file)
        buttons_layout.addWidget(save_btn)
        
        # Quick copy to cloud folder
        cloud_btn = QPushButton("☁️ Save to Downloads")
        cloud_btn.setObjectName("secondary_button")
        cloud_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cloud_btn.clicked.connect(self.export_to_downloads)
        cloud_btn.setToolTip("Save to Downloads folder for easy upload to cloud storage")
        buttons_layout.addWidget(cloud_btn)
        
        buttons_layout.addStretch()
        layout.addLayout(buttons_layout)
        
        # Info message
        info_label = QLabel(
            "💡 Tip: After saving, you can:\n"
            "  • Email the file to yourself\n"
            "  • Upload to Google Drive/Dropbox/OneDrive\n"
            "  • Copy to USB drive for safekeeping"
        )
        info_label.setObjectName("muted")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # Last backup info
        self.last_backup_label = QLabel("No backup created yet")
        self.last_backup_label.setObjectName("muted")
        layout.addWidget(self.last_backup_label)
        
        return section
    
    def _create_import_section(self):
        """Create import/restore section"""
        section = QFrame()
        section.setObjectName("card")
        layout = QVBoxLayout(section)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("📥 Import Backup")
        title.setObjectName("subtitle")
        layout.addWidget(title)
        
        description = QLabel(
            "Restore your habits from a backup file.\n"
            "⚠️ Warning: This will replace all existing data!"
        )
        description.setObjectName("muted")
        description.setWordWrap(True)
        layout.addWidget(description)
        
        # Merge option
        self.merge_checkbox = QCheckBox("🔀 Merge with existing data (keep current habits)")
        self.merge_checkbox.setChecked(False)
        layout.addWidget(self.merge_checkbox)
        
        # Password for decryption
        decrypt_layout = QHBoxLayout()
        decrypt_layout.addWidget(QLabel("Password (if encrypted):"))
        
        self.import_password_input = QLineEdit()
        self.import_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.import_password_input.setPlaceholderText("Enter password")
        self.import_password_input.setFixedWidth(300)
        decrypt_layout.addWidget(self.import_password_input)
        decrypt_layout.addStretch()
        
        layout.addLayout(decrypt_layout)
        
        # Import button
        import_btn = QPushButton("📂 Select Backup File to Import")
        import_btn.setObjectName("primary_button")
        import_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        import_btn.clicked.connect(self.import_from_file)
        layout.addWidget(import_btn)
        
        return section
    
    def _create_email_section(self):
        """Create simple tips section instead of complex email config"""
        section = QFrame()
        section.setObjectName("card")
        layout = QVBoxLayout(section)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("💡 Backup Tips")
        title.setObjectName("subtitle")
        layout.addWidget(title)
        
        tips = QLabel(
            "After creating a backup file:\n\n"
            "📧 Email: Attach the file to an email and send to yourself\n"
            "☁️ Cloud: Upload to Google Drive, Dropbox, or OneDrive\n"
            "💾 USB: Copy to a USB drive for offline backup\n"
            "📱 Phone: Transfer to your phone via cable or cloud\n\n"
            "Remember: Keep your password safe if you encrypted the backup!"
        )
        tips.setObjectName("muted")
        tips.setWordWrap(True)
        layout.addWidget(tips)
        
        return section
    
    def on_encrypt_toggled(self, checked):
        """Show/hide password field"""
        self.export_password_frame.setVisible(checked)
    
    def export_to_file(self):
        """Export backup to file"""
        try:
            # Get export data
            json_data = self.export_mgr.export_to_json_string()
            
            # Encrypt if needed
            if self.encrypt_checkbox.isChecked():
                password = self.export_password_input.text()
                if not password:
                    QMessageBox.warning(self, "Password Required", 
                                      "Please enter a password to encrypt the backup.")
                    return
                
                encrypted_data = EncryptionManager.encrypt_data(json_data, password)
                data_to_save = encrypted_data
                default_ext = "encrypted"
            else:
                data_to_save = json_data
                default_ext = "json"
            
            # Get filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            default_filename = f"habit_backup_{timestamp}.{default_ext}"
            
            filepath, _ = QFileDialog.getSaveFileName(
                self,
                "Save Backup File",
                os.path.join(BACKUP_DIR, default_filename),
                f"Backup Files (*.{default_ext});;All Files (*.*)"
            )
            
            if not filepath:
                return
            
            # Save file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(data_to_save)
            
            # Update last backup
            self.last_backup_label.setText(
                f"✅ Last backup: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"File: {os.path.basename(filepath)}"
            )
            
            QMessageBox.information(self, "Backup Successful",
                                  f"Backup saved successfully!\n\n{filepath}")
            
        except Exception as e:
            QMessageBox.critical(self, "Export Failed", f"Failed to export backup:\n{str(e)}")
    
    def export_to_downloads(self):
        """Export backup directly to Downloads folder"""
        try:
            # Get export data
            json_data = self.export_mgr.export_to_json_string()
            
            # Encrypt if needed
            if self.encrypt_checkbox.isChecked():
                password = self.export_password_input.text()
                if not password:
                    QMessageBox.warning(self, "Password Required", 
                                      "Please enter a password to encrypt the backup.")
                    return
                
                encrypted_data = EncryptionManager.encrypt_data(json_data, password)
                data_to_save = encrypted_data
                default_ext = "encrypted"
            else:
                data_to_save = json_data
                default_ext = "json"
            
            # Get Downloads folder
            import os
            if os.name == 'nt':  # Windows
                downloads_path = os.path.join(os.path.expanduser('~'), 'Downloads')
            else:  # Mac/Linux
                downloads_path = os.path.join(os.path.expanduser('~'), 'Downloads')
            
            # Create filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"habit_backup_{timestamp}.{default_ext}"
            filepath = os.path.join(downloads_path, filename)
            
            # Save file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(data_to_save)
            
            # Update last backup
            self.last_backup_label.setText(
                f"✅ Last backup: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"File: {filename}\n"
                f"Location: Downloads folder"
            )
            
            QMessageBox.information(self, "Backup Saved",
                                  f"Backup saved to Downloads folder!\n\n"
                                  f"File: {filename}\n\n"
                                  f"You can now:\n"
                                  f"• Email this file to yourself\n"
                                  f"• Upload to Google Drive/Dropbox\n"
                                  f"• Copy to USB drive")
            
        except Exception as e:
            QMessageBox.critical(self, "Export Failed", f"Failed to export backup:\n{str(e)}")
    
    def import_from_file(self):
        """Import backup from file"""
        try:
            # Get file
            filepath, _ = QFileDialog.getOpenFileName(
                self,
                "Select Backup File",
                BACKUP_DIR,
                "Backup Files (*.json *.encrypted);;All Files (*.*)"
            )
            
            if not filepath:
                return
            
            # Read file
            with open(filepath, 'r', encoding='utf-8') as f:
                data = f.read()
            
            # Decrypt if needed
            if filepath.endswith('.encrypted'):
                password = self.import_password_input.text()
                if not password:
                    QMessageBox.warning(self, "Password Required",
                                      "This backup is encrypted. Please enter the password.")
                    return
                
                try:
                    data = EncryptionManager.decrypt_data(data, password)
                except Exception:
                    QMessageBox.critical(self, "Wrong Password",
                                       "Failed to decrypt. Wrong password or corrupted file.")
                    return
            
            # Confirm import
            merge = self.merge_checkbox.isChecked()
            action = "merge with" if merge else "replace"
            
            reply = QMessageBox.question(
                self,
                "Confirm Import",
                f"This will {action} your current data.\n\n"
                f"{'Existing habits will be kept and updated.' if merge else 'All existing data will be deleted!'}\n\n"
                "Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return
            
            # Import
            stats = self.import_mgr.import_from_json_string(data, merge=merge)
            
            if 'error' in stats:
                QMessageBox.critical(self, "Import Failed",
                                   f"Import failed:\n{stats['error']}")
                return
            
            # Show results
            message = "Import successful!\n\n"
            message += f"Habits imported: {stats.get('habits_imported', 0)}\n"
            message += f"Habits updated: {stats.get('habits_updated', 0)}\n"
            message += f"Completions imported: {stats.get('completions_imported', 0)}\n"
            message += f"Completions updated: {stats.get('completions_updated', 0)}"
            
            QMessageBox.information(self, "Import Successful", message)
            
        except Exception as e:
            QMessageBox.critical(self, "Import Failed", f"Failed to import backup:\n{str(e)}")
    
    def refresh(self):
        """Refresh screen"""
        pass