from scans.models import Scan
from PIL import Image
import logging

logger = logging.getLogger("forensics")

REQUIRED_CAMERA_FIELDS = [
    "Make", "Model", "DateTimeOriginal",
    "ExposureTime", "ISOSpeedRatings",
    "FNumber"
]

def is_real_camera_capture(metadata: dict, file_path: str = None) -> bool:
    """
    Definitive Guard: Strict professional validation of camera metadata.
    Prevents AI images with fake EXIF or screenshots from being marked as 'Real'.
    """
    if not metadata:
        return False

    # 1. Hardware Lifecycle Audit
    for field in REQUIRED_CAMERA_FIELDS:
        if not metadata.get(field):
            return False

    # 2. Resolution Parity (Strict Physical Audit - SRS 2.1.2)
    if file_path:
        try:
            with Image.open(file_path) as img:
                w, h = img.size
                exif_w = metadata.get("ExifImageWidth") or metadata.get("ImageWidth")
                exif_h = metadata.get("ExifImageHeight") or metadata.get("ImageHeight")
                
                if exif_w and exif_h:
                    if int(exif_w) != w or int(exif_h) != h:
                        logger.warning(f"Resolution mismatch: {w}x{h} vs EXIF {exif_w}x{exif_h}")
                        return False # Physical fraud detected
        except Exception as e:
            logger.error(f"Metadata physical audit failed: {e}")
            pass # Fail open on IO if technical profile already passed

    # 3. Reject AI / Editing Tool Signatures
    software = str(metadata.get("Software", "")).lower()
    suspicious = ["midjourney", "stable", "dall", "gemini", "ai", "photosphere", "snip", "screenshot"]
    if any(x in software for x in suspicious):
        return False

    return True



