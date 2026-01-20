import os
import django
import sys
import traceback

# Setup Django environment
sys.path.append(os.path.join(os.path.dirname(__file__), 'dcats_backend'))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dcats_backend.settings_new")

try:
    print("Attempting django.setup()...")
    django.setup()
    print("django.setup() successful!")
except Exception as e:
    print(f"FAILED django.setup(): {e}")
    traceback.print_exc()
    sys.exit(1)

print("\n--- Testing logs.middleware import ---")
try:
    from logs import middleware
    print("Successfully imported logs.middleware")
except Exception as e:
    print(f"FAILED to import logs.middleware: {e}")
    traceback.print_exc()
