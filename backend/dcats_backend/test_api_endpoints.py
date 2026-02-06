"""
Test Backend API Endpoints
Verifies all critical API endpoints are responding correctly
"""
import requests
import json
from pathlib import Path

BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

print("=" * 100)
print("BACKEND API ENDPOINT TESTING")
print("=" * 100)
print()

# Test endpoints (no authentication required)
public_endpoints = [
    {"url": f"{BASE_URL}/admin/", "name": "Django Admin", "method": "GET"},
    {"url": f"{BASE_URL}/api/token/", "name": "Token Endpoint (POST)", "method": "POST"},
]

# Test endpoints (authentication may be required, expect 401 or 403)
protected_endpoints = [
    {"url": f"{API_BASE}/dashboard/", "name": "Dashboard", "method": "GET"},
    {"url": f"{API_BASE}/scans/", "name": "Scans List", "method": "GET"},
    {"url": f"{API_BASE}/cases/", "name": "Cases List", "method": "GET"},
    {"url": f"{API_BASE}/reports/", "name": "Reports List", "method": "GET"},
    {"url": f"{API_BASE}/users/me/", "name": "User Profile", "method": "GET"},
]

print("Testing Public Endpoints:")
print("-" * 100)

for endpoint in public_endpoints:
    try:
        response = requests.get(endpoint["url"], timeout=5)
        status = "✅ ONLINE" if response.status_code < 500 else "❌ ERROR"
        print(f"  {endpoint['name']:30} → Status: {response.status_code:3} | {status}")
    except requests.exceptions.ConnectionError:
        print(f"  {endpoint['name']:30} → ❌ SERVER NOT RUNNING")
    except Exception as e:
        print(f"  {endpoint['name']:30} → ❌ ERROR: {str(e)[:40]}")

print()
print("Testing Protected Endpoints (expect 401/403 without auth):")
print("-" * 100)

for endpoint in protected_endpoints:
    try:
        response = requests.get(endpoint["url"], timeout=5)
        if response.status_code in [200, 401, 403]:
            status = "✅ RESPONDING"
        else:
            status = "⚠️  UNEXPECTED STATUS"
        print(f"  {endpoint['name']:30} → Status: {response.status_code:3} | {status}")
    except requests.exceptions.ConnectionError:
        print(f"  {endpoint['name']:30} → ❌ SERVER NOT RUNNING")
    except Exception as e:
        print(f"  {endpoint['name']:30} → ❌ ERROR: {str(e)[:40]}")

print()
print("=" * 100)
print("RECOMMENDATION:")
if any(True for e in public_endpoints):
    print("If server is not running, start it with: python manage.py runserver")
print("=" * 100)
