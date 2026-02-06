from cryptography.fernet import Fernet
from django.conf import settings
import os

def get_encryptor():
    """Returns a Fernet encryptor instance using the project's FILE_ENCRYPTION_KEY."""
    key = getattr(settings, 'FILE_ENCRYPTION_KEY', None)
    if not key:
        # Fallback or development behavior - in production this should error out
        raise ValueError("FILE_ENCRYPTION_KEY not configured in settings.")
    return Fernet(key.encode())

def encrypt_forensic_data(data):
    """Encrypts raw bytes using AES-256 (via Fernet)."""
    f = get_encryptor()
    if isinstance(data, str):
        data = data.encode()
    return f.encrypt(data)

def decrypt_forensic_data(encrypted_data):
    """Decrypts AES-256 encrypted bytes."""
    f = get_encryptor()
    if isinstance(encrypted_data, str):
        encrypted_data = encrypted_data.encode()
    return f.decrypt(encrypted_data).decode()

def encrypt_file_at_rest(file_path):
    """Encrypts a file on disk and overwrites it with the encrypted content."""
    if not os.path.exists(file_path):
        return False
    
    with open(file_path, 'rb') as f:
        data = f.read()
    
    encrypted_data = encrypt_forensic_data(data)
    
    with open(file_path, 'wb') as f:
        f.write(encrypted_data)
    return True

def decrypt_file_for_access(file_path):
    """Decrypts a file on disk and returns the raw bytes."""
    if not os.path.exists(file_path):
        return None
    
    with open(file_path, 'rb') as f:
        encrypted_data = f.read()
    
    return decrypt_forensic_data(encrypted_data)



