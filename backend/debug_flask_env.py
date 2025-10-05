import requests
import json

# Test the Flask app endpoints
def test_endpoints():
    base_url = "http://localhost:5000"
    
    print("=== Testing Flask App Environment ===")
    
    # Test health endpoint
    print("\n1. Testing /health endpoint:")
    try:
        response = requests.get(f"{base_url}/health")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test test-translate endpoint
    print("\n2. Testing /test-translate endpoint:")
    try:
        response = requests.get(f"{base_url}/test-translate")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test a simple translation
    print("\n3. Testing /translate endpoint:")
    try:
        payload = {
            "text": "Hello world",
            "source_lang": "en",
            "target_lang": "es"
        }
        response = requests.post(f"{base_url}/translate", json=payload)
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_endpoints()