import base64
import hashlib
import secrets
import hmac
from typing import Union, Tuple
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class EncryptionManager:
    """Handles encryption and decryption operations"""
    
    def __init__(self):
        self._fernet_key = self._get_or_create_fernet_key()
        self._fernet = Fernet(self._fernet_key)
    
    def _get_or_create_fernet_key(self) -> bytes:
        """Get or create a Fernet encryption key"""
        # In production, this should be stored securely (e.g., in environment variables)
        key_material = settings.SECRET_KEY.encode()
        
        # Derive a proper Fernet key from the secret
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'abluso_salt',  # In production, use a random salt stored securely
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(key_material))
        return key
    
    def encrypt_string(self, data: str) -> str:
        """Encrypt a string and return base64-encoded result"""
        try:
            encrypted_data = self._fernet.encrypt(data.encode())
            return base64.urlsafe_b64encode(encrypted_data).decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt_string(self, encrypted_data: str) -> str:
        """Decrypt base64-encoded encrypted data"""
        try:
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode())
            decrypted_data = self._fernet.decrypt(encrypted_bytes)
            return decrypted_data.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    def encrypt_dict(self, data: dict) -> str:
        """Encrypt a dictionary as JSON string"""
        import json
        json_str = json.dumps(data, sort_keys=True)
        return self.encrypt_string(json_str)
    
    def decrypt_dict(self, encrypted_data: str) -> dict:
        """Decrypt data and parse as JSON dictionary"""
        import json
        json_str = self.decrypt_string(encrypted_data)
        return json.loads(json_str)
    
    def generate_random_key(self, length: int = 32) -> str:
        """Generate a cryptographically secure random key"""
        return secrets.token_urlsafe(length)
    
    def hash_password(self, password: str, salt: str = None) -> Tuple[str, str]:
        """Hash a password with salt"""
        if salt is None:
            salt = secrets.token_hex(16)
        
        # Use PBKDF2 for password hashing
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt.encode(),
            iterations=100000,
        )
        
        password_hash = base64.urlsafe_b64encode(kdf.derive(password.encode())).decode()
        return password_hash, salt
    
    def verify_password(self, password: str, password_hash: str, salt: str) -> bool:
        """Verify a password against its hash"""
        try:
            computed_hash, _ = self.hash_password(password, salt)
            return hmac.compare_digest(password_hash, computed_hash)
        except Exception as e:
            logger.error(f"Password verification failed: {e}")
            return False


class APIKeyManager:
    """Manages API key generation and validation"""
    
    def __init__(self, encryption_manager: EncryptionManager):
        self.encryption = encryption_manager
    
    def generate_api_key(self, user_id: str, permissions: list = None) -> Tuple[str, str]:
        """Generate a new API key and its hash"""
        # Generate a random API key
        api_key = f"abluso_{secrets.token_urlsafe(32)}"
        
        # Create key metadata
        key_data = {
            "user_id": user_id,
            "permissions": permissions or [],
            "created_at": hashlib.sha256(api_key.encode()).hexdigest()[:16]
        }
        
        # Hash the API key for storage
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        return api_key, key_hash
    
    def validate_api_key(self, api_key: str, stored_hash: str) -> bool:
        """Validate an API key against its stored hash"""
        computed_hash = hashlib.sha256(api_key.encode()).hexdigest()
        return hmac.compare_digest(stored_hash, computed_hash)
    
    def extract_key_info(self, api_key: str) -> dict:
        """Extract metadata from an API key (if embedded)"""
        if not api_key.startswith("abluso_"):
            return {}
        
        # In a real implementation, you might embed metadata in the key
        # For now, we'll return basic info
        return {
            "prefix": "abluso",
            "length": len(api_key),
            "created_timestamp": hashlib.sha256(api_key.encode()).hexdigest()[:16]
        }


class DataMasking:
    """Handles sensitive data masking and anonymization"""
    
    @staticmethod
    def mask_email(email: str) -> str:
        """Mask email address for logging"""
        if "@" not in email:
            return "***"
        
        local, domain = email.split("@", 1)
        if len(local) <= 2:
            masked_local = "*" * len(local)
        else:
            masked_local = local[0] + "*" * (len(local) - 2) + local[-1]
        
        return f"{masked_local}@{domain}"
    
    @staticmethod
    def mask_ip_address(ip: str) -> str:
        """Mask IP address for logging"""
        if "." in ip:  # IPv4
            parts = ip.split(".")
            if len(parts) == 4:
                return f"{parts[0]}.{parts[1]}.*.{parts[3]}"
        elif ":" in ip:  # IPv6
            parts = ip.split(":")
            if len(parts) >= 4:
                return f"{parts[0]}:{parts[1]}:*:*:{parts[-1]}"
        
        return "***"
    
    @staticmethod
    def mask_phone_number(phone: str) -> str:
        """Mask phone number"""
        # Remove non-digits
        digits = ''.join(filter(str.isdigit, phone))
        
        if len(digits) >= 10:
            return f"***-***-{digits[-4:]}"
        elif len(digits) >= 7:
            return f"***-{digits[-4:]}"
        else:
            return "***"
    
    @staticmethod
    def mask_credit_card(cc_number: str) -> str:
        """Mask credit card number"""
        digits = ''.join(filter(str.isdigit, cc_number))
        
        if len(digits) >= 16:
            return f"****-****-****-{digits[-4:]}"
        elif len(digits) >= 12:
            return f"****-****-{digits[-4:]}"
        else:
            return "****"
    
    @staticmethod
    def mask_sensitive_data(data: dict, sensitive_fields: list = None) -> dict:
        """Mask sensitive fields in a dictionary"""
        if sensitive_fields is None:
            sensitive_fields = [
                'password', 'token', 'secret', 'key', 'auth',
                'email', 'phone', 'ssn', 'credit_card', 'ip_address'
            ]
        
        masked_data = data.copy()
        
        for key, value in masked_data.items():
            if isinstance(value, str):
                key_lower = key.lower()
                
                if any(field in key_lower for field in sensitive_fields):
                    if 'email' in key_lower:
                        masked_data[key] = DataMasking.mask_email(value)
                    elif 'ip' in key_lower or 'address' in key_lower:
                        masked_data[key] = DataMasking.mask_ip_address(value)
                    elif 'phone' in key_lower:
                        masked_data[key] = DataMasking.mask_phone_number(value)
                    elif 'credit' in key_lower or 'card' in key_lower:
                        masked_data[key] = DataMasking.mask_credit_card(value)
                    else:
                        # Generic masking
                        if len(value) > 4:
                            masked_data[key] = value[:2] + "*" * (len(value) - 4) + value[-2:]
                        else:
                            masked_data[key] = "*" * len(value)
            
            elif isinstance(value, dict):
                masked_data[key] = DataMasking.mask_sensitive_data(value, sensitive_fields)
        
        return masked_data


class SecurityUtils:
    """General security utility functions"""
    
    @staticmethod
    def generate_csrf_token() -> str:
        """Generate a CSRF token"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def validate_csrf_token(token: str, expected: str) -> bool:
        """Validate a CSRF token"""
        return hmac.compare_digest(token, expected)
    
    @staticmethod
    def generate_secure_filename(original_filename: str) -> str:
        """Generate a secure filename for uploads"""
        # Remove path components and dangerous characters
        import re
        import os
        
        # Get file extension
        name, ext = os.path.splitext(original_filename)
        
        # Clean the name
        clean_name = re.sub(r'[^\w\-_\.]', '_', name)
        clean_name = re.sub(r'[_]{2,}', '_', clean_name)  # Collapse multiple underscores
        clean_name = clean_name.strip('_.')
        
        # Limit length
        if len(clean_name) > 50:
            clean_name = clean_name[:50]
        
        # Add timestamp to avoid conflicts
        timestamp = secrets.token_hex(4)
        
        return f"{clean_name}_{timestamp}{ext.lower()}"
    
    @staticmethod
    def is_safe_url(url: str, allowed_hosts: list = None) -> bool:
        """Check if a URL is safe for redirects"""
        from urllib.parse import urlparse
        
        if not url:
            return False
        
        parsed = urlparse(url)
        
        # Reject URLs with schemes other than http/https
        if parsed.scheme and parsed.scheme not in ['http', 'https']:
            return False
        
        # If allowed_hosts is specified, check against it
        if allowed_hosts and parsed.netloc:
            return parsed.netloc in allowed_hosts
        
        # For relative URLs, they're generally safe
        if not parsed.netloc:
            return True
        
        return True
    
    @staticmethod
    def sanitize_user_input(input_string: str, max_length: int = 1000) -> str:
        """Sanitize user input for safe processing"""
        if not isinstance(input_string, str):
            return ""
        
        # Limit length
        if len(input_string) > max_length:
            input_string = input_string[:max_length]
        
        # Remove potentially dangerous characters
        import re
        
        # Remove null bytes
        input_string = input_string.replace('\x00', '')
        
        # Remove control characters except common whitespace
        input_string = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', input_string)
        
        # Strip and normalize whitespace
        input_string = ' '.join(input_string.split())
        
        return input_string


# Global instances
encryption_manager = EncryptionManager()
api_key_manager = APIKeyManager(encryption_manager)
data_masking = DataMasking()
security_utils = SecurityUtils()