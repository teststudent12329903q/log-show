import json

try:
    with open("performance_logs.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"Successfully loaded {len(data)} records")
    print(f"First record keys: {list(data[0].keys())}")
except Exception as e:
    print(f"Error loading JSON: {e}")
