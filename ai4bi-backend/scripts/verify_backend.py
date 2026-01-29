import requests
import sys

try:
    response = requests.get("http://127.0.0.1:8000/api/health")
    response.raise_for_status()
    print("Health check passed!")
    print(response.json())
except Exception as e:
    print(f"Health check failed: {e}")
    sys.exit(1)
