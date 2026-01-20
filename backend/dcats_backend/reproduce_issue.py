import os
import sys
from pathlib import Path

# Setup Django environment
backend_dir = r'c:\Users\dell\Downloads\FinalAssignment\FinalAssignment\Cybersecurity_project\DCATS\backend\dcats_backend'
sys.path.append(backend_dir)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings_new')

import django
django.setup()

from osint.services import AIDetectionService
from PIL import Image

def test_reproduction():
    # Mock a file path (doesn't need to exist for some checks, but let's create a dummy image)
    test_image_path = 'repro_test.png'
    img = Image.new('RGB', (1024, 1024), color = (73, 109, 137))
    img.save(test_image_path)
    
    filename = 'Gemini_Generated_Image_7ibolp7ibolp7ibo.png'
    
    print(f"Testing filename: {filename}")
    result = AIDetectionService.analyze_image(test_image_path, filename=filename)
    
    print(f"Status: {result.get('status')}")
    if result.get('status') == 'success':
        data = result.get('data', {})
        print(f"Score: {data.get('score')}")
        print(f"Verdict: {data.get('verdict')}")
        print(f"Indicators: {data.get('indicators')}")
    else:
        print(f"Error: {result.get('message')}")

    os.remove(test_image_path)

if __name__ == "__main__":
    test_reproduction()
