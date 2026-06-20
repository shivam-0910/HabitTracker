"""
Encryption Manager - Encrypt/Decrypt backup files
"""
from cryptography.fernet import Fernet
import base64
import hashlib


class EncryptionManager:
    """Handles encryption and decryption of backup data"""
    
    @staticmethod
    def generate_key_from_password(password: str) -> bytes:
        """
        Generate encryption key from password
        Uses SHA-256 to create a valid Fernet key
        """
        # Hash password to get consistent 32-byte key
        key = hashlib.sha256(password.encode()).digest()
        # Base64 encode for Fernet
        return base64.urlsafe_b64encode(key)
    
    @staticmethod
    def encrypt_data(data: str, password: str) -> str:
        """
        Encrypt data with password
        Args:
            data: Plain text data (JSON string)
            password: User password
        Returns:
            Encrypted data as string
        """
        try:
            key = EncryptionManager.generate_key_from_password(password)
            fernet = Fernet(key)
            
            # Encrypt
            encrypted = fernet.encrypt(data.encode())
            
            # Return as base64 string
            return base64.b64encode(encrypted).decode()
        except Exception as e:
            raise Exception(f"Encryption failed: {e}")
    
    @staticmethod
    def decrypt_data(encrypted_data: str, password: str) -> str:
        """
        Decrypt data with password
        Args:
            encrypted_data: Encrypted string
            password: User password
        Returns:
            Decrypted plain text (JSON string)
        """
        try:
            key = EncryptionManager.generate_key_from_password(password)
            fernet = Fernet(key)
            
            # Decode from base64
            encrypted = base64.b64decode(encrypted_data.encode())
            
            # Decrypt
            decrypted = fernet.decrypt(encrypted)
            
            return decrypted.decode()
        except Exception as e:
            raise Exception(f"Decryption failed: Wrong password or corrupted data")