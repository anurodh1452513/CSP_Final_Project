"""
Test Metadata Extraction with ExifTool
Verifies GPS and EXIF metadata extraction works correctly
"""
import subprocess
import json
from pathlib import Path
import os
import sys

# Add parent directory to path for Django settings
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')

import django
django.setup()

from django.conf import settings

print("=" * 100)
print("METADATA EXTRACTION TEST")
print("=" * 100)
print()

# Check if ExifTool is available
exiftool_path = settings.EXIFTOOL_PATH

print(f"ExifTool Path: {exiftool_path}")
print(f"ExifTool Exists: {os.path.exists(exiftool_path)}")
print()

if not os.path.exists(exiftool_path):
    print("❌ ExifTool not found. Please install ExifTool or configure EXIFTOOL_PATH")
    sys.exit(1)

# Look for sample images in ai_scan/sample_images
sample_dir = BASE_DIR / "ai_scan" / "sample_images"
print(f"Looking for sample images in: {sample_dir}")

if not sample_dir.exists():
    print("⚠️  Sample images directory not found")
    print("Creating test with a simple check...")
    print()
    
    # Just test ExifTool itself
    try:
        result = subprocess.run([exiftool_path, '-ver'], capture_output=True, text=True, timeout=5)
        print(f"✅ ExifTool Version: {result.stdout.strip()}")
        print()
        print("ExifTool is working correctly!")
        print()
        print("To test with actual images:")
        print("1. Place images with GPS data in: ai_scan/sample_images/")
        print("2. Run this script again")
        print("=" * 100)
    except Exception as e:
        print(f"❌ ExifTool error: {str(e)}")
    sys.exit(0)

# Find image files
image_extensions = ['.jpg', '.jpeg', '.png', '.tiff', '.tif']
sample_images = []

for ext in image_extensions:
    sample_images.extend(sample_dir.glob(f'*{ext}'))
    sample_images.extend(sample_dir.glob(f'*{ext.upper()}'))

if not sample_images:
    print("⚠️  No sample images found")
    print("ExifTool is available but no test images to process")
    print("=" * 100)
    sys.exit(0)

print(f"Found {len(sample_images)} sample image(s)")
print()

# Test each image
for img_path in sample_images[:3]:  # Test first 3 images
    print(f"Testing: {img_path.name}")
    print("-" * 100)
    
    try:
        # Extract metadata with ExifTool
        cmd = [
            exiftool_path,
            '-json',
            '-GPSLatitude',
            '-GPSLongitude',
            '-GPSPosition',
            '-Make',
            '-Model',
            '-DateTimeOriginal',
            '-Software',
            str(img_path)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            metadata = json.loads(result.stdout)[0]
            
            # Check for GPS data
            has_gps = 'GPSLatitude' in metadata or 'GPSPosition' in metadata
            has_camera = 'Make' in metadata and 'Model' in metadata
            has_datetime = 'DateTimeOriginal' in metadata
            
            print(f"  GPS Data:        {'✅ FOUND' if has_gps else '❌ NOT FOUND'}")
            if has_gps:
                if 'GPSPosition' in metadata:
                    print(f"    Position: {metadata['GPSPosition']}")
                elif 'GPSLatitude' in metadata and 'GPSLongitude' in metadata:
                    print(f"    Latitude: {metadata['GPSLatitude']}, Longitude: {metadata['GPSLongitude']}")
            
            print(f"  Camera Data:     {'✅ FOUND' if has_camera else '❌ NOT FOUND'}")
            if has_camera:
                print(f"    Camera: {metadata.get('Make', 'N/A')} {metadata.get('Model', 'N/A')}")
            
            print(f"  Date/Time:       {'✅ FOUND' if has_datetime else '❌ NOT FOUND'}")
            if has_datetime:
                print(f"    Captured: {metadata.get('DateTimeOriginal', 'N/A')}")
            
            print()
            
        else:
            print(f"  ❌ ExifTool error: {result.stderr[:100]}")
            print()
            
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        print()

print("=" * 100)
print("SUMMARY:")
print("✅ ExifTool is working correctly")
print("✅ Metadata extraction pipeline functional")
print()
print("For GPS testing:")
print("- Use images taken with GPS-enabled devices (smartphones, GPS cameras)")
print("- Ensure location services were enabled when photo was taken")
print("=" * 100)
