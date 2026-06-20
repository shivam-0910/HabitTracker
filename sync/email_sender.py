"""
Email Sender - Send backup via email
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
import os


class EmailSender:
    """Sends backup files via email"""
    
    @staticmethod
    def send_backup_email(
        recipient_email: str,
        backup_data: str,
        encrypted: bool = False,
        sender_email: str = None,
        sender_password: str = None
    ) -> bool:
        """
        Send backup via email as attachment
        Args:
            recipient_email: Email to send backup to
            backup_data: JSON backup data (or encrypted data)
            encrypted: Whether data is encrypted
            sender_email: Gmail address (optional, for custom sender)
            sender_password: Gmail app password (optional)
        Returns:
            True if sent successfully
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = sender_email or recipient_email  # Send to self by default
            msg['To'] = recipient_email
            msg['Subject'] = f"Habit Tracker Backup - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            
            # Email body
            body = f"""
Habit Tracker Backup

Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Encrypted: {'Yes' if encrypted else 'No'}

This is an automated backup of your habit tracking data.

To restore:
1. Open Habit Tracker app
2. Go to 'Backup & Sync' screen
3. Click 'Import Backup'
4. Select this file
{"5. Enter your password to decrypt" if encrypted else ""}

Keep this backup safe!
"""
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Create attachment
            filename = f"habit_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            filename += ".encrypted" if encrypted else ".json"
            
            attachment = MIMEBase('application', 'octet-stream')
            attachment.set_payload(backup_data.encode())
            encoders.encode_base64(attachment)
            attachment.add_header('Content-Disposition', f'attachment; filename={filename}')
            
            msg.attach(attachment)
            
            # Send email
            # Note: This requires Gmail "App Password" - regular password won't work
            # Users need to enable 2FA and create app password
            
            if sender_email and sender_password:
                # Use provided credentials
                server = smtplib.SMTP('smtp.gmail.com', 587)
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(msg)
                server.quit()
                return True
            else:
                # Can't send without credentials
                return False
                
        except Exception as e:
            print(f"Email sending failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    @staticmethod
    def save_backup_file(backup_data: str, filepath: str, encrypted: bool = False) -> bool:
        """
        Save backup to file instead of emailing
        Args:
            backup_data: Backup data
            filepath: Where to save
            encrypted: Whether encrypted
        Returns:
            True if successful
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(backup_data)
            return True
        except Exception as e:
            print(f"Save failed: {e}")
            return False