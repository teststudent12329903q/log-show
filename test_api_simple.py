
import requests

print("Testing API endpoints...")

print("\n1. Testing /api/ai-log-analysis...")
response = requests.get("http://localhost:8000/api/ai-log-analysis")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    print("Success!")

print("\n2. Testing /api/trace-ids...")
response = requests.get("http://localhost:8000/api/trace-ids?limit=5")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    print("Success!")

print("\n3. Testing main page /...")
response = requests.get("http://localhost:8000/")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    print("Success! Page loaded.")
    with open("test_index.html", "w", encoding="utf-8") as f:
        f.write(response.text)
    print("Saved page to test_index.html")

print("\nDone!")
