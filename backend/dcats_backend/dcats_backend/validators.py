import os
from django.core.exceptions import ValidationError


def validate_file_size(value):
    """Validate file size (max 100MB)"""
    max_size = 100 * 1024 * 1024  # 100MB
    if value.size > max_size:
        raise ValidationError(f'File size cannot exceed 100MB. Current size: {value.size / (1024*1024):.1f}MB')


def validate_file_extension(value):
    """Validate allowed file extensions"""
    allowed_extensions = [
        # Images
        '.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.tiff', '.svg',
        # Videos
        '.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm',
        # Audio
        '.mp3', '.wav', '.ogg', '.m4a', '.aac',
        # Documents
        '.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx', '.csv'
    ]

    ext = os.path.splitext(value.name)[1].lower()
    if ext not in allowed_extensions:
        raise ValidationError(f'File extension "{ext}" is not allowed. Allowed extensions: {", ".join(allowed_extensions)}')


def validate_url(value):
    """Validate URL format"""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError as DjangoValidationError

    validator = URLValidator()
    try:
        validator(value)
    except DjangoValidationError:
        raise ValidationError('Invalid URL format')


def validate_scan_title(value):
    """Validate scan title length and content"""
    if len(value) > 255:
        raise ValidationError('Scan title cannot exceed 255 characters')

    # Check for potentially harmful characters
    harmful_chars = ['<', '>', '"', "'", ';', '--', '/*', '*/']
    for char in harmful_chars:
        if char in value:
            raise ValidationError(f'Invalid character "{char}" in scan title')



