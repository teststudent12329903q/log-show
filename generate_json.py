import json
import csv
import uuid
from datetime import datetime, timedelta

# Services list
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

# Generate microservice logs
print("Generating microservice logs...")
all_logs = []
trace_ids = []
for _ in range(100):
    trace = generate_trace()
    all_logs.extend(trace)
    if trace:
        trace_ids.append(trace[0]["trace_id"])

# Sort by time (newest first)
all_logs.sort(key=lambda x: x["log_time"], reverse=True)

with open("simulated_microservice_logs.json", "w", encoding="utf-8") as f:
    json.dump(all_logs, f, indent=2, ensure_ascii=False)

print("[OK] simulated_microservice_logs.json created")

# Generate AI analysis results
print("\nGenerating AI analysis results...")
analysis_results = []
exception_types = [
    "Database connection pool exhausted",
    "Third-party API timeout", 
    "Memory leak", 
    "Cache breakdown", 
    "MQ message accumulation"
]
root_causes = [
    "Connection pool size too small to handle peak traffic",
    "Network fluctuation causing timeout",
    "Object not released",
    "Hot key massive access",
    "Consumer consumption speed slow"
]
solutions = [
    "1. Increase connection pool size; 2. Optimize SQL queries; 3. Add connection pool monitoring",
    "1. Increase retry attempts; 2. Set reasonable timeout; 3. Add circuit breaker mechanism",
    "1. Check object lifecycle; 2. Use weak references; 3. Add GC monitoring",
    "1. Pre-heat hot data; 2. Use Bloom filter; 3. Increase cache expiration time",
    "1. Increase consumer count; 2. Optimize consumption logic; 3. Add message monitoring"
]

for i in range(10):
    analysis_results.append({
        "service_name": services[i % len(services)],
        "exception_type": exception_types[i % 5],
        "root_cause": root_causes[i % 5],
        "solution": solutions[i % 5],
        "risk_level": ["High", "Medium", "High", "Medium", "Low"][i % 5],
        "suggestion_priority": ["P0", "P1", "P0", "P1", "P2"][i % 5],
        "detected_at": (datetime.now() - timedelta(hours=i)).strftime("%Y-%m-%d %H:%M:%S")
    })

with open("ai_log_analysis_results.json", "w", encoding="utf-8") as f:
    json.dump(analysis_results, f, indent=2, ensure_ascii=False)

print("[OK] ai_log_analysis_results.json created")

# Generate performance logs in new format
print("\nGenerating performance logs...")
performance_logs = []
current_time = datetime.now()

log_levels = ["ERROR", "WARN", "INFO"]
log_messages = {
    "ERROR": ["service timeout", "connection refused", "database connection failed", "request processing failed"],
    "WARN": ["retry triggered", "high latency warning", "memory usage above threshold", "thread pool near capacity"],
    "INFO": ["service healthy", "request processed", "connection established", "heartbeat ok"]
}

for _ in range(50):
    for service in services:
        # Generate random performance metrics
        cpu_usage = 20 + hash(service + str(_)) % 60
        memory_usage = 30 + hash(service) % 40
        response_time = 50 + hash(service + str(_)) % 200
        
        # Determine metric summary based on metrics
        if cpu_usage > 80 or memory_usage > 85 or response_time > 150:
            metric_summary = "系统资源严重偏高，服务可能卡死"
        elif cpu_usage > 60 or memory_usage > 70 or response_time > 100:
            metric_summary = "系统资源偏高"
        else:
            metric_summary = "系统资源正常"
        
        # Generate log entries
        logs = []
        log_count = 2 + hash(service) % 3
        log_time = current_time
        log_summary = ""
        
        error_count = 0
        warn_count = 0
        
        for i in range(log_count):
            if hash(service + str(_) + str(i)) % 3 == 0 and error_count == 0:
                level = "ERROR"
                error_count += 1
            elif hash(service + str(_) + str(i)) % 3 == 1 and warn_count < 2:
                level = "WARN"
                warn_count += 1
            else:
                level = "INFO"
            
            message_list = log_messages[level]
            message = message_list[hash(service + str(i)) % len(message_list)]
            
            logs.append({
                "timestamp": log_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "level": level,
                "message": message
            })
            log_time += timedelta(seconds=30)
        
        # Generate log summary
        if error_count > 0:
            log_summary = f"服务在一分钟内出现{error_count}次错误"
            if warn_count > 0:
                log_summary += f"并触发{warn_count}次重试"
        elif warn_count > 0:
            log_summary = f"服务在一分钟内出现{warn_count}次警告"
        else:
            log_summary = "服务运行正常"
        
        # Determine status
        if cpu_usage > 80 or memory_usage > 85 or response_time > 150 or error_count > 0:
            status = "critical"
        elif cpu_usage > 60 or memory_usage > 70 or response_time > 100 or warn_count > 0:
            status = "warning"
        else:
            status = "healthy"
        
        # Use consistent trace_id from microservice logs
        trace_idx = (_ * len(services) + services.index(service)) % len(trace_ids)
        perf_trace_id = trace_ids[trace_idx]
        
        performance_logs.append({
            "user_id": f"u{str(hash(service))[-3:]}",
            "trace_id": perf_trace_id,
            "service_name": service,
            "metric": [
                {"name": "cpu_usage", "value": cpu_usage, "unit": "%"},
                {"name": "memory_usage", "value": memory_usage, "unit": "%"},
                {"name": "response_time", "value": response_time, "unit": "ms"}
            ],
            "metric_summary": metric_summary,
            "log": logs,
            "log_summary": log_summary,
            "status": status,
            "total_tasks": 100 + hash(service + str(_)) % 500,
            "normal_tasks": 80 + hash(service) % 100,
            "abnormal_tasks": hash(service + str(_)) % 20,
            "blocked_tasks": hash(service) % 10,
            "warning_tasks": hash(service + str(_)) % 15
        })
    
    current_time -= timedelta(minutes=5)

with open("performance_logs.json", "w", encoding="utf-8") as f:
    json.dump(performance_logs, f, indent=2, ensure_ascii=False)

print("[OK] performance_logs.json created")

print("\nAll JSON files generated successfully!")
