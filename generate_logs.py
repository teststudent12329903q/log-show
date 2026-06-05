import csv
import uuid
from datetime import datetime, timedelta

services = [
    "gateway-service",
    "auth-service", 
    "user-service",
    "order-service",
    "pay-service",
    "goods-service",
    "cart-service",
    "notify-service"
]

def generate_trace():
    trace_id = str(uuid.uuid4())
    timestamp = datetime.now() - timedelta(hours=float(int(uuid.uuid4().hex[:8], 16))/1e8)
    
    logs = []
    current_time = timestamp
    
    # Scenario 1: Normal order process
    if hash(trace_id) % 3 == 0:
        steps = [
            ("gateway-service", "Info", "Request received, routing to auth-service"),
            ("auth-service", "Info", "User authentication successful, uid:1001"),
            ("user-service", "Info", "Querying user info, uid:1001"),
            ("order-service", "Info", "Order created successfully, orderId:ORD001"),
            ("goods-service", "Info", "Inventory deduction successful"),
            ("pay-service", "Info", "Payment successful, amount:99.9"),
            ("cart-service", "Info", "Cart cleared"),
            ("notify-service", "Info", "Sending order notification")
        ]
    
    # Scenario 2: Order creation failed (database timeout)
    elif hash(trace_id) % 3 == 1:
        steps = [
            ("gateway-service", "Info", "Request received, routing to auth-service"),
            ("auth-service", "Info", "User authentication successful, uid:1002"),
            ("user-service", "Info", "Querying user info, uid:1002"),
            ("order-service", "Error", "Order creation failed: database connection timeout"),
            ("order-service", "Warn", "Retrying order creation..."),
            ("order-service", "Error", "Failed again, error logged"),
            ("notify-service", "Warn", "Order creation failed, notifying user")
        ]
    
    # Scenario 3: Payment failed (third-party API issue)
    else:
        steps = [
            ("gateway-service", "Info", "Request received, routing to auth-service"),
            ("auth-service", "Info", "User authentication successful, uid:1003"),
            ("user-service", "Info", "Querying user info, uid:1003"),
            ("order-service", "Info", "Order created successfully, orderId:ORD003"),
            ("goods-service", "Info", "Inventory deduction successful"),
            ("pay-service", "Error", "Third-party payment API call failed: connection timeout"),
            ("pay-service", "Warn", "Retrying payment..."),
            ("pay-service", "Error", "Retry failed, order rolled back"),
            ("goods-service", "Warn", "Inventory rollback"),
            ("notify-service", "Warn", "Payment failed, notifying user")
        ]
    
    for service, level, message in steps:
        current_time += timedelta(milliseconds=100 + hash(trace_id) % 500)
        logs.append({
            "log_time": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            "service_name": service,
            "log_level": level,
            "log_content": message,
            "trace_id": trace_id,
            "client_ip": f"192.168.1.{hash(trace_id) % 254}"
        })
    
    return logs

# Generate 100 complete call traces
all_logs = []
for _ in range(100):
    all_logs.extend(generate_trace())

# Write to CSV
with open("simulated_microservice_logs.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=["log_time", "service_name", "log_level", "log_content", "trace_id", "client_ip"])
    writer.writeheader()
    writer.writerows(sorted(all_logs, key=lambda x: x["log_time"], reverse=True))

print("Log file generated successfully!")

# Generate AI analysis results
analysis_results = []
for i in range(10):
    analysis_results.append({
        "service_name": services[i % len(services)],
        "exception_type": ["Database connection pool exhausted", "Third-party API timeout", "Memory leak", "Cache breakdown", "MQ message accumulation"][i % 5],
        "root_cause": ["Connection pool size too small to handle peak traffic", "Network fluctuation causing timeout", "Object not released", "Hot key massive access", "Consumer consumption speed slow"][i % 5],
        "solution": ["1. Increase connection pool size; 2. Optimize SQL queries; 3. Add connection pool monitoring", 
                     "1. Increase retry attempts; 2. Set reasonable timeout; 3. Add circuit breaker mechanism",
                     "1. Check object lifecycle; 2. Use weak references; 3. Add GC monitoring",
                     "1. Pre-heat hot data; 2. Use Bloom filter; 3. Increase cache expiration time",
                     "1. Increase consumer count; 2. Optimize consumption logic; 3. Add message monitoring"][i % 5],
        "risk_level": ["High", "Medium", "High", "Medium", "Low"][i % 5],
        "suggestion_priority": ["P0", "P1", "P0", "P1", "P2"][i % 5]
    })

with open("ai_log_analysis_results.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=["service_name", "exception_type", "root_cause", "solution", "risk_level", "suggestion_priority"])
    writer.writeheader()
    writer.writerows(analysis_results)

print("AI analysis results file generated successfully!")