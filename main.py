# -*- coding: utf-8 -*-
"""
Smart Log Analysis Platform - Backend API
Supports JSON file input with API interface for future expansion
"""

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import json
import pandas as pd
from datetime import datetime

app = FastAPI(title="Smart Log Analysis Platform - Hackathon",
              description="Microservice log analysis platform with JSON-based data input and API interfaces")

app.add_middleware(CORSMiddleware, 
                   allow_origins=["*"],
                   allow_credentials=True,
                   allow_methods=["*"],
                   allow_headers=["*"])

# File paths - can be replaced with API calls in future
LOG_FILE_PATH = "simulated_microservice_logs.json"
AI_ANALYSIS_FILE_PATH = "ai_log_analysis_results.json"
PERFORMANCE_FILE_PATH = "performance_logs.json"

def load_json_file(file_path):
    """Load JSON file content - wrapper for future API integration"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return []

def get_logs_from_source():
    """Get logs from source - currently from JSON file, can be replaced with API call"""
    return load_json_file(LOG_FILE_PATH)

def get_ai_analysis_from_source():
    """Get AI analysis from source - currently from JSON file, can be replaced with API call"""
    return load_json_file(AI_ANALYSIS_FILE_PATH)

def get_performance_logs_from_source():
    """Get performance logs from source - currently from JSON file, can be replaced with API call"""
    return load_json_file(PERFORMANCE_FILE_PATH)

@app.get("/api/ai-log-analysis")
def ai_analysis():
    """Get AI log analysis results and statistics"""
    logs = get_logs_from_source()
    ai_results = get_ai_analysis_from_source()
    
    # Calculate statistics
    level_cnt = {}
    service_set = set()
    for log in logs:
        level = log.get("log_level", "Info")
        level_cnt[level] = level_cnt.get(level, 0) + 1
        service_set.add(log.get("service_name", ""))
    
    total = len(logs)
    service_cnt = len(service_set)
    
    # Count high-risk issues
    high_risk_count = sum(1 for r in ai_results if r.get("risk_level") == "High")
    
    return {
        "summary": {
            "content": f"System collected {total} logs from {service_cnt} microservices. Overall running smoothly. High-risk anomalies detected in order/pay/user services, mainly related to database timeout, third-party API errors, and memory leaks."
        },
        "level_statistics": {
            "Error": level_cnt.get("Error", 0),
            "Warn": level_cnt.get("Warn", 0),
            "Info": level_cnt.get("Info", 0),
            "Debug": level_cnt.get("Debug", 0)
        },
        "ai_analysis_list": ai_results,
        "monitor_alerts": [
            f"{high_risk_count} high-risk issues found, concentrated in order and payment core services",
            "Error logs increased by 230% in the last 10 minutes, potential service avalanche risk",
            "Priority fixes: Database connection pool, third-party API retry strategy, memory leak fixes"
        ]
    }

@app.get("/api/logs")
def get_logs(limit: int = 50):
    """Get latest logs with optional limit"""
    logs = get_logs_from_source()
    logs.sort(key=lambda x: x["log_time"], reverse=True)
    return logs[:limit]

@app.get("/api/logs/trace/{trace_id}")
def get_trace_logs(trace_id: str):
    """Get all logs for a specific trace ID"""
    logs = get_logs_from_source()
    trace_logs = [log for log in logs if log.get("trace_id") == trace_id]
    trace_logs.sort(key=lambda x: x["log_time"], ascending=True)
    
    services = list({log.get("service_name") for log in trace_logs})
    level_counts = {}
    for log in trace_logs:
        level = log.get("log_level", "Info")
        level_counts[level] = level_counts.get(level, 0) + 1
    
    total_time = ""
    if len(trace_logs) >= 2:
        first_time = datetime.strptime(trace_logs[0]["log_time"], "%Y-%m-%d %H:%M:%S")
        last_time = datetime.strptime(trace_logs[-1]["log_time"], "%Y-%m-%d %H:%M:%S")
        duration = (last_time - first_time).total_seconds()
        total_time = f"{duration:.2f}s"
    
    return {
        "trace_id": trace_id,
        "total_logs": len(trace_logs),
        "services": services,
        "duration": total_time,
        "level_counts": {
            "Error": level_counts.get("Error", 0),
            "Warn": level_counts.get("Warn", 0),
            "Info": level_counts.get("Info", 0),
            "Debug": level_counts.get("Debug", 0)
        },
        "logs": trace_logs,
        "analysis": analyze_trace(trace_logs)
    }

def analyze_trace(trace_logs):
    """Analyze trace logs for issues and suggestions"""
    errors = [log for log in trace_logs if log.get("log_level") == "Error"]
    warns = [log for log in trace_logs if log.get("log_level") == "Warn"]
    
    analysis = {
        "summary": "Trace running normally",
        "issues": [],
        "suggestions": []
    }
    
    if len(errors) > 0:
        analysis["summary"] = f"{len(errors)} errors found in this trace"
        for log in errors:
            issue = {
                "service": log.get("service_name", ""),
                "time": log.get("log_time", ""),
                "message": log.get("log_content", "")
            }
            analysis["issues"].append(issue)
        
        analysis["suggestions"].append("Check error logs of related services to locate root cause")
        analysis["suggestions"].append("If database connection issue, consider increasing connection pool size")
        analysis["suggestions"].append("If third-party API issue, consider adding retry mechanism and timeout settings")
    
    if len(warns) > 0:
        if analysis["summary"] == "Trace running normally":
            analysis["summary"] = f"{len(warns)} warnings found in this trace"
        else:
            analysis["summary"] += f" and {len(warns)} warnings"
        
        analysis["suggestions"].append("Pay attention to warning messages to prevent potential issues")
    
    return analysis

@app.get("/api/trace-ids")
def get_trace_ids(limit: int = 20):
    """Get unique trace IDs with log counts"""
    logs = get_logs_from_source()
    trace_counts = {}
    for log in logs:
        trace_id = log.get("trace_id")
        if trace_id:
            trace_counts[trace_id] = trace_counts.get(trace_id, 0) + 1
    
    sorted_traces = sorted(trace_counts.items(), key=lambda x: x[1], reverse=True)
    return [{"trace_id": idx, "count": val} for idx, val in sorted_traces[:limit]]

@app.get("/api/performance")
def get_performance_logs(limit: int = 50, service_name: str = None):
    """Get performance logs with optional filtering"""
    logs = get_performance_logs_from_source()
    
    if service_name:
        logs = [log for log in logs if log.get("service_name") == service_name]
    
    # Sort by timestamp (newest first)
    logs.sort(key=lambda x: x["log"][0]["timestamp"] if x.get("log") else "", reverse=True)
    return logs[:limit]

@app.get("/api/service-status")
def get_service_status():
    """Get current status of all microservices"""
    logs = get_performance_logs_from_source()
    ai_results = get_ai_analysis_from_source()
    
    # Get latest performance data for each service
    latest_data = {}
    for log in logs:
        service = log.get("service_name")
        current_timestamp = log["log"][0]["timestamp"] if log.get("log") else ""
        if service not in latest_data:
            latest_data[service] = log
        else:
            existing_timestamp = latest_data[service]["log"][0]["timestamp"] if latest_data[service].get("log") else ""
            if current_timestamp > existing_timestamp:
                latest_data[service] = log
    
    # Analyze service status
    services_status = []
    for service, data in latest_data.items():
        # Extract metrics from new format
        cpu_usage = 0
        memory_usage = 0
        response_time = 0
        for metric in data.get("metric", []):
            if metric["name"] == "cpu_usage":
                cpu_usage = metric["value"]
            elif metric["name"] == "memory_usage":
                memory_usage = metric["value"]
            elif metric["name"] == "response_time":
                response_time = metric["value"]
        
        # Get status from data or determine based on metrics
        status = data.get("status", "healthy")
        if status == "critical":
            status_label = "Critical"
            status_color = "#ff4757"
        elif status == "warning":
            status_label = "Warning"
            status_color = "#ffa502"
        else:
            status_label = "Healthy"
            status_color = "#2ed573"
        
        # Get task statistics
        total_tasks = data.get("total_tasks", 0)
        normal_tasks = data.get("normal_tasks", 0)
        abnormal_tasks = data.get("abnormal_tasks", 0)
        blocked_tasks = data.get("blocked_tasks", 0)
        warning_tasks = data.get("warning_tasks", 0)
        
        # Get related AI analysis issues
        related_issues = [r for r in ai_results if r.get("service_name") == service]
        
        services_status.append({
            "service_name": service,
            "status": status,
            "status_label": status_label,
            "status_color": status_color,
            "response_time_ms": response_time,
            "cpu_usage_percent": cpu_usage,
            "memory_usage_percent": memory_usage,
            "metric_summary": data.get("metric_summary", ""),
            "log_summary": data.get("log_summary", ""),
            "total_tasks": total_tasks,
            "normal_tasks": normal_tasks,
            "abnormal_tasks": abnormal_tasks,
            "blocked_tasks": blocked_tasks,
            "warning_tasks": warning_tasks,
            "related_issues": related_issues,
            "timestamp": data["log"][0]["timestamp"] if data.get("log") else ""
        })
    
    # Sort by status priority (critical first)
    status_order = {"critical": 0, "warning": 1, "healthy": 2}
    services_status.sort(key=lambda x: status_order.get(x["status"], 2))
    
    return {
        "services": services_status,
        "summary": {
            "total_services": len(services_status),
            "critical_count": sum(1 for s in services_status if s["status"] == "critical"),
            "warning_count": sum(1 for s in services_status if s["status"] == "warning"),
            "healthy_count": sum(1 for s in services_status if s["status"] == "healthy")
        }
    }

@app.get("/api/service-flow")
def get_service_flow():
    """Get service flow data for visualization"""
    logs = get_logs_from_source()
    
    # Build service connections based on trace logs
    connections = {}
    for log in logs:
        trace_id = log.get("trace_id")
        service = log.get("service_name")
        
        if trace_id not in connections:
            connections[trace_id] = []
        
        if service not in connections[trace_id]:
            connections[trace_id].append(service)
    
    # Count connection frequencies
    flow_counts = {}
    for trace, services in connections.items():
        for i in range(len(services) - 1):
            key = f"{services[i]} -> {services[i+1]}"
            flow_counts[key] = flow_counts.get(key, 0) + 1
    
    # Build flow data
    flow_data = []
    services = set()
    for connection, count in flow_counts.items():
        source, target = connection.split(" -> ")
        services.add(source)
        services.add(target)
        flow_data.append({
            "source": source,
            "target": target,
            "count": count,
            "frequency": count / len(connections) * 100
        })
    
    # Sort by frequency
    flow_data.sort(key=lambda x: x["count"], reverse=True)
    
    return {
        "nodes": list(services),
        "edges": flow_data,
        "total_traces": len(connections),
        "total_connections": len(flow_data)
    }

@app.get("/", response_class=HTMLResponse)
def index():
    """Serve the main dashboard page"""
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
