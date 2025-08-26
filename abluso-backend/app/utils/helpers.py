import hashlib
import uuid
import re
import json
import base64
import secrets
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, timedelta, timezone
from pathlib import Path
import mimetypes
import logging

logger = logging.getLogger(__name__)


class DateTimeUtils:
    """Date and time utility functions"""
    
    @staticmethod
    def utcnow() -> datetime:
        """Get current UTC datetime"""
        return datetime.now(timezone.utc)
    
    @staticmethod
    def format_datetime(dt: datetime, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
        """Format datetime to string"""
        return dt.strftime(format_str)
    
    @staticmethod
    def parse_datetime(dt_str: str, format_str: str = "%Y-%m-%d %H:%M:%S") -> datetime:
        """Parse datetime from string"""
        return datetime.strptime(dt_str, format_str)
    
    @staticmethod
    def iso_format(dt: datetime) -> str:
        """Convert datetime to ISO format string"""
        return dt.isoformat()
    
    @staticmethod
    def from_iso(iso_str: str) -> datetime:
        """Parse datetime from ISO format string"""
        return datetime.fromisoformat(iso_str)
    
    @staticmethod
    def time_ago(dt: datetime) -> str:
        """Get human-readable time difference"""
        now = DateTimeUtils.utcnow()
        diff = now - dt
        
        if diff.days > 0:
            return f"{diff.days} day{'s' if diff.days != 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours != 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        else:
            return "just now"
    
    @staticmethod
    def duration_string(start: datetime, end: datetime) -> str:
        """Get duration string between two datetimes"""
        diff = end - start
        
        if diff.days > 0:
            return f"{diff.days}d {diff.seconds // 3600}h {(diff.seconds % 3600) // 60}m"
        elif diff.seconds > 3600:
            return f"{diff.seconds // 3600}h {(diff.seconds % 3600) // 60}m {diff.seconds % 60}s"
        elif diff.seconds > 60:
            return f"{diff.seconds // 60}m {diff.seconds % 60}s"
        else:
            return f"{diff.seconds}s"


class HashUtils:
    """Hashing and checksum utilities"""
    
    @staticmethod
    def md5_hash(data: Union[str, bytes]) -> str:
        """Generate MD5 hash"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        return hashlib.md5(data).hexdigest()
    
    @staticmethod
    def sha256_hash(data: Union[str, bytes]) -> str:
        """Generate SHA256 hash"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        return hashlib.sha256(data).hexdigest()
    
    @staticmethod
    def sha1_hash(data: Union[str, bytes]) -> str:
        """Generate SHA1 hash"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        return hashlib.sha1(data).hexdigest()
    
    @staticmethod
    def file_hash(file_path: Path, algorithm: str = "sha256") -> str:
        """Generate hash of file contents"""
        hash_func = getattr(hashlib, algorithm)()
        
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_func.update(chunk)
        
        return hash_func.hexdigest()
    
    @staticmethod
    def dict_hash(data: Dict[Any, Any], algorithm: str = "md5") -> str:
        """Generate hash of dictionary (sorted keys)"""
        json_str = json.dumps(data, sort_keys=True, separators=(',', ':'))
        hash_func = getattr(hashlib, algorithm)()
        hash_func.update(json_str.encode('utf-8'))
        return hash_func.hexdigest()


class ValidationUtils:
    """Data validation utilities"""
    
    @staticmethod
    def is_valid_email(email: str) -> bool:
        """Validate email address format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def is_valid_ip(ip: str) -> bool:
        """Validate IP address (IPv4 or IPv6)"""
        import ipaddress
        try:
            ipaddress.ip_address(ip)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """Validate URL format"""
        pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        return re.match(pattern, url, re.IGNORECASE) is not None
    
    @staticmethod
    def is_valid_uuid(uuid_str: str) -> bool:
        """Validate UUID format"""
        try:
            uuid.UUID(uuid_str)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def is_safe_filename(filename: str) -> bool:
        """Check if filename is safe for storage"""
        # Check for dangerous characters and patterns
        dangerous_patterns = [
            r'\.\.', r'/', r'\\', r':', r'\*', r'\?', r'"', r'<', r'>', r'\|',
            r'^\.', r'\.$', r'^CON$', r'^PRN$', r'^AUX$', r'^NUL$',
            r'^COM[1-9]$', r'^LPT[1-9]$'
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, filename, re.IGNORECASE):
                return False
        
        # Check length
        if len(filename) > 255:
            return False
        
        return True
    
    @staticmethod
    def sanitize_filename(filename: str, max_length: int = 255) -> str:
        """Sanitize filename for safe storage"""
        # Remove or replace dangerous characters
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        filename = re.sub(r'\.\.+', '.', filename)
        filename = filename.strip('. ')
        
        # Truncate if too long
        if len(filename) > max_length:
            name, ext = Path(filename).stem, Path(filename).suffix
            max_name_len = max_length - len(ext)
            filename = name[:max_name_len] + ext
        
        return filename


class FileUtils:
    """File handling utilities"""
    
    @staticmethod
    def get_file_size(file_path: Path) -> int:
        """Get file size in bytes"""
        return file_path.stat().st_size
    
    @staticmethod
    def format_file_size(size_bytes: int) -> str:
        """Format file size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} PB"
    
    @staticmethod
    def get_mime_type(file_path: Path) -> str:
        """Get MIME type of file"""
        mime_type, _ = mimetypes.guess_type(str(file_path))
        return mime_type or 'application/octet-stream'
    
    @staticmethod
    def is_text_file(file_path: Path) -> bool:
        """Check if file is a text file"""
        mime_type = FileUtils.get_mime_type(file_path)
        return mime_type.startswith('text/') or mime_type in [
            'application/json', 'application/xml', 'application/javascript'
        ]
    
    @staticmethod
    def read_file_chunks(file_path: Path, chunk_size: int = 8192):
        """Read file in chunks (generator)"""
        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                yield chunk
    
    @staticmethod
    def safe_write_file(file_path: Path, content: Union[str, bytes], backup: bool = True):
        """Safely write file with optional backup"""
        if backup and file_path.exists():
            backup_path = file_path.with_suffix(f'.bak.{int(datetime.now().timestamp())}')
            file_path.rename(backup_path)
        
        mode = 'w' if isinstance(content, str) else 'wb'
        with open(file_path, mode) as f:
            f.write(content)


class DataUtils:
    """Data manipulation utilities"""
    
    @staticmethod
    def deep_merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
        """Deep merge two dictionaries"""
        result = dict1.copy()
        
        for key, value in dict2.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = DataUtils.deep_merge_dicts(result[key], value)
            else:
                result[key] = value
        
        return result
    
    @staticmethod
    def flatten_dict(data: Dict, separator: str = '.', prefix: str = '') -> Dict:
        """Flatten nested dictionary"""
        flattened = {}
        
        for key, value in data.items():
            new_key = f"{prefix}{separator}{key}" if prefix else key
            
            if isinstance(value, dict):
                flattened.update(DataUtils.flatten_dict(value, separator, new_key))
            else:
                flattened[new_key] = value
        
        return flattened
    
    @staticmethod
    def filter_dict(data: Dict, keys: List[str], exclude: bool = False) -> Dict:
        """Filter dictionary by keys"""
        if exclude:
            return {k: v for k, v in data.items() if k not in keys}
        else:
            return {k: v for k, v in data.items() if k in keys}
    
    @staticmethod
    def chunk_list(lst: List, chunk_size: int) -> List[List]:
        """Split list into chunks"""
        return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]
    
    @staticmethod
    def remove_duplicates(lst: List, key_func=None) -> List:
        """Remove duplicates from list"""
        if key_func is None:
            return list(dict.fromkeys(lst))
        
        seen = set()
        result = []
        for item in lst:
            key = key_func(item)
            if key not in seen:
                seen.add(key)
                result.append(item)
        
        return result


class StringUtils:
    """String manipulation utilities"""
    
    @staticmethod
    def camel_to_snake(name: str) -> str:
        """Convert camelCase to snake_case"""
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()
    
    @staticmethod
    def snake_to_camel(name: str) -> str:
        """Convert snake_case to camelCase"""
        components = name.split('_')
        return components[0] + ''.join(word.capitalize() for word in components[1:])
    
    @staticmethod
    def truncate(text: str, length: int, suffix: str = '...') -> str:
        """Truncate string to specified length"""
        if len(text) <= length:
            return text
        return text[:length - len(suffix)] + suffix
    
    @staticmethod
    def generate_random_string(length: int, include_special: bool = False) -> str:
        """Generate random string"""
        import string
        
        chars = string.ascii_letters + string.digits
        if include_special:
            chars += '!@#$%^&*()_+-=[]{}|;:,.<>?'
        
        return ''.join(secrets.choice(chars) for _ in range(length))
    
    @staticmethod
    def mask_sensitive(text: str, mask_char: str = '*', visible_chars: int = 4) -> str:
        """Mask sensitive string showing only first/last characters"""
        if len(text) <= visible_chars * 2:
            return mask_char * len(text)
        
        visible_start = visible_chars
        visible_end = visible_chars
        mask_length = len(text) - visible_start - visible_end
        
        return text[:visible_start] + mask_char * mask_length + text[-visible_end:]


class NetworkUtils:
    """Network-related utilities"""
    
    @staticmethod
    def is_private_ip(ip: str) -> bool:
        """Check if IP address is private"""
        import ipaddress
        try:
            ip_obj = ipaddress.ip_address(ip)
            return ip_obj.is_private
        except ValueError:
            return False
    
    @staticmethod
    def is_local_ip(ip: str) -> bool:
        """Check if IP address is local (loopback)"""
        import ipaddress
        try:
            ip_obj = ipaddress.ip_address(ip)
            return ip_obj.is_loopback
        except ValueError:
            return False
    
    @staticmethod
    def get_ip_info(ip: str) -> Dict[str, Any]:
        """Get information about IP address"""
        import ipaddress
        try:
            ip_obj = ipaddress.ip_address(ip)
            return {
                "address": str(ip_obj),
                "version": ip_obj.version,
                "is_private": ip_obj.is_private,
                "is_loopback": ip_obj.is_loopback,
                "is_multicast": ip_obj.is_multicast,
                "is_reserved": ip_obj.is_reserved,
                "is_global": ip_obj.is_global if hasattr(ip_obj, 'is_global') else False
            }
        except ValueError:
            return {"error": "Invalid IP address"}


class EncodingUtils:
    """Encoding and decoding utilities"""
    
    @staticmethod
    def base64_encode(data: Union[str, bytes]) -> str:
        """Base64 encode data"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        return base64.b64encode(data).decode('ascii')
    
    @staticmethod
    def base64_decode(data: str) -> bytes:
        """Base64 decode data"""
        return base64.b64decode(data)
    
    @staticmethod
    def url_safe_base64_encode(data: Union[str, bytes]) -> str:
        """URL-safe Base64 encode"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        return base64.urlsafe_b64encode(data).decode('ascii')
    
    @staticmethod
    def url_safe_base64_decode(data: str) -> bytes:
        """URL-safe Base64 decode"""
        return base64.urlsafe_b64decode(data)
    
    @staticmethod
    def hex_encode(data: Union[str, bytes]) -> str:
        """Hex encode data"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        return data.hex()
    
    @staticmethod
    def hex_decode(data: str) -> bytes:
        """Hex decode data"""
        return bytes.fromhex(data)


class PerformanceUtils:
    """Performance monitoring utilities"""
    
    @staticmethod
    def timing_decorator(func):
        """Decorator to measure function execution time"""
        import functools
        import time
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            
            logger.info(f"{func.__name__} executed in {end_time - start_time:.4f} seconds")
            return result
        
        return wrapper
    
    @staticmethod
    def memory_usage():
        """Get current memory usage"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        
        return {
            "rss": memory_info.rss,  # Resident Set Size
            "vms": memory_info.vms,  # Virtual Memory Size
            "percent": process.memory_percent(),
            "available": psutil.virtual_memory().available
        }
    
    @staticmethod
    def cpu_usage():
        """Get current CPU usage"""
        import psutil
        
        return {
            "percent": psutil.cpu_percent(interval=1),
            "count": psutil.cpu_count(),
            "freq": psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None
        }