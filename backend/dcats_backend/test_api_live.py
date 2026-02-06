import requests
import json

# Test configuration
BASE_URL = "http://127.0.0.1:8000/api"

def test_endpoint(name, method, endpoint, data=None, headers=None):
    """Test an API endpoint and return results"""
    url = f"{BASE_URL}{endpoint}"
    print(f"\n{'='*60}")
    print(f"Testing: {name}")
    print(f"URL: {url}")
    print(f"Method: {method}")
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, timeout=5)
        elif method == "POST":
            response = requests.post(url, json=data, headers=headers, timeout=5)
        else:
            print(f"Unsupported method: {method}")
            return
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        try:
            response_data = response.json()
            print(f"Response Body: {json.dumps(response_data, indent=2)}")
        except:
            print(f"Response Body (text): {response.text[:200]}")
        
        return response
    except requests.exceptions.ConnectionError:
        print("❌ CONNECTION ERROR: Cannot connect to server")
        print("Make sure the backend server is running on http://127.0.0.1:8000")
        return None
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return None

# Test 1: Health check (if available)
print("\n" + "="*60)
print("DCATS API ENDPOINT TESTING")
print("="*60)

# Test 2: Token endpoint without credentials (should fail gracefully)
test_endpoint(
    "Token Endpoint - No Credentials",
    "POST",
    "/token/",
    data={}
)

# Test 3: Token endpoint with test credentials
test_endpoint(
    "Token Endpoint - Test Credentials",
    "POST",
    "/token/",
    data={
        "username": "admin@example.com",
        "password": "testpassword",
        "role": "ADMIN"
    }
)

# Test 4: Dashboard endpoint (should require auth)
test_endpoint(
    "Dashboard Endpoint - No Auth",
    "GET",
    "/v1/dashboard/"
)

print("\n" + "="*60)
print("TESTING COMPLETE")
print("="*60)
print("\nNOTE: Some endpoints are expected to return 401/400 errors")
print("The important thing is that the server responds without crashes.")
