
import requests
import json

print("Testing API endpoints...\n")

try:
    print("1. Testing /api/ai-log-analysis...")
    response = requests.get("http://localhost:8000/api/ai-log-analysis")
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print("   ✓ Success!")
        print(f"   - Total logs: {data['level_statistics']['Info'] + data['level_statistics']['Warn'] + data['level_statistics']['Error'] + data['level_statistics'].get('Debug', 0)}")
    else:
        print(f"   ✗ Error: {response.text}")
except Exception as e:
    print(f"   ✗ Exception: {e}")

print("\n2. Testing /api/trace-ids...")
try:
    response = requests.get("http://localhost:8000/api/trace-ids?limit=5")
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print("   ✓ Success!")
        print(f"   - Got {len(data)} trace IDs")
        for i, trace in enumerate(data[:3], 1):
            print(f"     {i}. {trace['trace_id'][:18]}... ({trace['count']} logs)")
    else:
        print(f"   ✗ Error: {response.text}")
except Exception as e:
    print(f"   ✗ Exception: {e}")

print("\n3. Testing main page /...")
try:
    response = requests.get("http://localhost:8000/")
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print("   ✓ Success! Page loaded.")
        print(f"   - Content length: {len(response.content)}")
    else:
        print(f"   ✗ Error: {response.text}")
except Exception as e:
    print(f"   ✗ Exception: {e}")

print("\nAll API tests completed!")
