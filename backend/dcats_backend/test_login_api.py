import requests
import time

def test_login():
    url = "http://127.0.0.1:8000/api/token/"
    payload = {
        "email": "narendra11@gmail.com",
        "password": "Nari225@",
        "role": "Admin"
    }
    
    print(f"Testing login at {url}...")
    start = time.time()
    try:
        response = requests.post(url, json=payload, timeout=10)
        duration = time.time() - start
        print(f"Status Code: {response.status_code}")
        print(f"Response Time: {duration:.2f}s")
        print(f"Response Body: {response.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_login()
