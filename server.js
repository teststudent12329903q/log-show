const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = 8000;

const mimeTypes = {
    '.html': 'text/html',
    '.js': 'text/javascript',
    '.css': 'text/css',
    '.json': 'application/json',
    '.png': 'image/png',
    '.jpg': 'image/jpg',
    '.gif': 'image/gif',
    '.svg': 'image/svg+xml',
    '.ico': 'image/x-icon'
};

const server = http.createServer((req, res) => {
    console.log(`${req.method} ${req.url}`);

    // API endpoints
    if (req.url === '/api/ai-log-analysis') {
        serveAIanalysis(res);
        return;
    }

    if (req.url === '/api/logs') {
        serveLogs(res);
        return;
    }

    if (req.url.startsWith('/api/logs/trace/')) {
        const traceId = req.url.split('/').pop();
        serveTraceLogs(res, traceId);
        return;
    }

    if (req.url === '/api/trace-ids') {
        serveTraceIds(res);
        return;
    }

    if (req.url.startsWith('/api/performance')) {
        servePerformanceLogs(res);
        return;
    }

    if (req.url === '/api/service-status') {
        serveServiceStatus(res);
        return;
    }

    if (req.url === '/api/service-flow') {
        serveServiceFlow(res);
        return;
    }

    // Serve static files
    let filePath = '.' + req.url;
    if (filePath === './') {
        filePath = './index.html';
    }

    const extname = String(path.extname(filePath)).toLowerCase();
    const contentType = mimeTypes[extname] || 'application/octet-stream';

    fs.readFile(filePath, (error, content) => {
        if (error) {
            if (error.code === 'ENOENT') {
                res.writeHead(404, { 'Content-Type': 'text/html' });
                res.end('404 Not Found', 'utf-8');
            } else {
                res.writeHead(500);
                res.end('Server Error: ' + error.code, 'utf-8');
            }
        } else {
            res.writeHead(200, { 'Content-Type': contentType });
            res.end(content, 'utf-8');
        }
    });
});

function serveAIanalysis(res) {
    fs.readFile('./simulated_microservice_logs.json', 'utf-8', (err, logsData) => {
        fs.readFile('./ai_log_analysis_results.json', 'utf-8', (err2, aiData) => {
            try {
                const logs = JSON.parse(logsData || '[]');
                const aiResults = JSON.parse(aiData || '[]');
                
                const levelCnt = {};
                const serviceSet = new Set();
                logs.forEach(log => {
                    const level = log.log_level || 'Info';
                    levelCnt[level] = (levelCnt[level] || 0) + 1;
                    serviceSet.add(log.service_name || '');
                });
                
                const highRiskCount = aiResults.filter(r => r.risk_level === 'High').length;
                
                const response = {
                    summary: {
                        content: `System collected ${logs.length} logs from ${serviceSet.size} microservices. Overall running smoothly. High-risk anomalies detected in order/pay/user services, mainly related to database timeout, third-party API errors, and memory leaks.`
                    },
                    level_statistics: {
                        Error: levelCnt.Error || 0,
                        Warn: levelCnt.Warn || 0,
                        Info: levelCnt.Info || 0,
                        Debug: levelCnt.Debug || 0
                    },
                    ai_analysis_list: aiResults,
                    monitor_alerts: [
                        `${highRiskCount} high-risk issues found, concentrated in order and payment core services`,
                        'Error logs increased by 230% in the last 10 minutes, potential service avalanche risk',
                        'Priority fixes: Database connection pool, third-party API retry strategy, memory leak fixes'
                    ]
                };
                
                res.writeHead(200, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify(response), 'utf-8');
            } catch (e) {
                res.writeHead(500, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify({ error: e.message }), 'utf-8');
            }
        });
    });
}

function serveLogs(res) {
    fs.readFile('./simulated_microservice_logs.json', 'utf-8', (err, data) => {
        try {
            const logs = JSON.parse(data || '[]');
            logs.sort((a, b) => new Date(b.log_time) - new Date(a.log_time));
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify(logs.slice(0, 50)), 'utf-8');
        } catch (e) {
            res.writeHead(500, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ error: e.message }), 'utf-8');
        }
    });
}

function serveTraceLogs(res, traceId) {
    fs.readFile('./simulated_microservice_logs.json', 'utf-8', (err, data) => {
        try {
            const allLogs = JSON.parse(data || '[]');
            const traceLogs = allLogs.filter(log => log.trace_id === traceId);
            traceLogs.sort((a, b) => new Date(a.log_time) - new Date(b.log_time));
            
            const services = [...new Set(traceLogs.map(log => log.service_name))];
            const levelCounts = {};
            traceLogs.forEach(log => {
                const level = log.log_level || 'Info';
                levelCounts[level] = (levelCounts[level] || 0) + 1;
            });
            
            let totalTime = '';
            if (traceLogs.length >= 2) {
                const first = new Date(traceLogs[0].log_time);
                const last = new Date(traceLogs[traceLogs.length - 1].log_time);
                const duration = (last - first) / 1000;
                totalTime = `${duration.toFixed(2)}s`;
            }
            
            const errors = traceLogs.filter(log => log.log_level === 'Error');
            const warns = traceLogs.filter(log => log.log_level === 'Warn');
            
            let analysis = { summary: 'Trace running normally', issues: [], suggestions: [] };
            if (errors.length > 0) {
                analysis.summary = `${errors.length} errors found in this trace`;
                analysis.issues = errors.map(log => ({
                    service: log.service_name,
                    time: log.log_time,
                    message: log.log_content
                }));
                analysis.suggestions = [
                    'Check error logs of related services to locate root cause',
                    'If database connection issue, consider increasing connection pool size',
                    'If third-party API issue, consider adding retry mechanism and timeout settings'
                ];
            }
            if (warns.length > 0) {
                if (analysis.summary === 'Trace running normally') {
                    analysis.summary = `${warns.length} warnings found in this trace`;
                } else {
                    analysis.summary += ` and ${warns.length} warnings`;
                }
                analysis.suggestions.push('Pay attention to warning messages to prevent potential issues');
            }
            
            const response = {
                trace_id: traceId,
                total_logs: traceLogs.length,
                services,
                duration: totalTime,
                level_counts: {
                    Error: levelCounts.Error || 0,
                    Warn: levelCounts.Warn || 0,
                    Info: levelCounts.Info || 0,
                    Debug: levelCounts.Debug || 0
                },
                logs: traceLogs,
                analysis
            };
            
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify(response), 'utf-8');
        } catch (e) {
            res.writeHead(500, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ error: e.message }), 'utf-8');
        }
    });
}

function serveTraceIds(res) {
    fs.readFile('./simulated_microservice_logs.json', 'utf-8', (err, data) => {
        try {
            const logs = JSON.parse(data || '[]');
            const traceCounts = {};
            logs.forEach(log => {
                if (log.trace_id) {
                    traceCounts[log.trace_id] = (traceCounts[log.trace_id] || 0) + 1;
                }
            });
            
            const sorted = Object.entries(traceCounts).sort((a, b) => b[1] - a[1]);
            const result = sorted.slice(0, 20).map(([trace_id, count]) => ({ trace_id, count }));
            
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify(result), 'utf-8');
        } catch (e) {
            res.writeHead(500, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ error: e.message }), 'utf-8');
        }
    });
}

function servePerformanceLogs(res) {
    fs.readFile('./performance_logs.json', 'utf-8', (err, data) => {
        try {
            const logs = JSON.parse(data || '[]');
            logs.sort((a, b) => {
                const aTime = a.log && a.log[0] ? a.log[0].timestamp : '';
                const bTime = b.log && b.log[0] ? b.log[0].timestamp : '';
                return bTime.localeCompare(aTime);
            });
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify(logs.slice(0, 50)), 'utf-8');
        } catch (e) {
            res.writeHead(500, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ error: e.message }), 'utf-8');
        }
    });
}

function serveServiceStatus(res) {
    fs.readFile('./performance_logs.json', 'utf-8', (err, perfData) => {
        fs.readFile('./ai_log_analysis_results.json', 'utf-8', (err2, aiData) => {
            try {
                const logs = JSON.parse(perfData || '[]');
                const aiResults = JSON.parse(aiData || '[]');
                
                const latestData = {};
                logs.forEach(log => {
                    const service = log.service_name;
                    const currentTime = log.log && log.log[0] ? log.log[0].timestamp : '';
                    if (!latestData[service] || currentTime > (latestData[service].log && latestData[service].log[0] ? latestData[service].log[0].timestamp : '')) {
                        latestData[service] = log;
                    }
                });
                
                const servicesStatus = [];
                Object.entries(latestData).forEach(([service, data]) => {
                    let cpu = 0, memory = 0, responseTime = 0;
                    data.metric?.forEach(m => {
                        if (m.name === 'cpu_usage') cpu = m.value;
                        if (m.name === 'memory_usage') memory = m.value;
                        if (m.name === 'response_time') responseTime = m.value;
                    });
                    
                    const status = data.status || 'healthy';
                    const statusConfig = {
                        critical: { label: 'Critical', color: '#ff4757' },
                        warning: { label: 'Warning', color: '#ffa502' },
                        healthy: { label: 'Healthy', color: '#2ed573' }
                    };
                    
                    servicesStatus.push({
                        service_name: service,
                        status,
                        status_label: statusConfig[status].label,
                        status_color: statusConfig[status].color,
                        response_time_ms: responseTime,
                        cpu_usage_percent: cpu,
                        memory_usage_percent: memory,
                        metric_summary: data.metric_summary || '',
                        log_summary: data.log_summary || '',
                        total_tasks: data.total_tasks || 0,
                        normal_tasks: data.normal_tasks || 0,
                        abnormal_tasks: data.abnormal_tasks || 0,
                        blocked_tasks: data.blocked_tasks || 0,
                        warning_tasks: data.warning_tasks || 0,
                        related_issues: aiResults.filter(r => r.service_name === service),
                        timestamp: data.log && data.log[0] ? data.log[0].timestamp : ''
                    });
                });
                
                servicesStatus.sort((a, b) => {
                    const order = { critical: 0, warning: 1, healthy: 2 };
                    return order[a.status] - order[b.status];
                });
                
                const response = {
                    services: servicesStatus,
                    summary: {
                        total_services: servicesStatus.length,
                        critical_count: servicesStatus.filter(s => s.status === 'critical').length,
                        warning_count: servicesStatus.filter(s => s.status === 'warning').length,
                        healthy_count: servicesStatus.filter(s => s.status === 'healthy').length
                    }
                };
                
                res.writeHead(200, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify(response), 'utf-8');
            } catch (e) {
                res.writeHead(500, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify({ error: e.message }), 'utf-8');
            }
        });
    });
}

function serveServiceFlow(res) {
    fs.readFile('./simulated_microservice_logs.json', 'utf-8', (err, data) => {
        try {
            const logs = JSON.parse(data || '[]');
            const connections = {};
            
            logs.forEach(log => {
                const traceId = log.trace_id;
                const service = log.service_name;
                if (!connections[traceId]) connections[traceId] = [];
                if (!connections[traceId].includes(service)) {
                    connections[traceId].push(service);
                }
            });
            
            const flowCounts = {};
            Object.values(connections).forEach(services => {
                for (let i = 0; i < services.length - 1; i++) {
                    const key = `${services[i]} -> ${services[i + 1]}`;
                    flowCounts[key] = (flowCounts[key] || 0) + 1;
                }
            });
            
            const flowData = [];
            const serviceSet = new Set();
            Object.entries(flowCounts).forEach(([conn, count]) => {
                const [source, target] = conn.split(' -> ');
                serviceSet.add(source);
                serviceSet.add(target);
                flowData.push({
                    source,
                    target,
                    count,
                    frequency: count / Object.keys(connections).length * 100
                });
            });
            
            flowData.sort((a, b) => b.count - a.count);
            
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({
                nodes: [...serviceSet],
                edges: flowData,
                total_traces: Object.keys(connections).length,
                total_connections: flowData.length
            }), 'utf-8');
        } catch (e) {
            res.writeHead(500, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ error: e.message }), 'utf-8');
        }
    });
}

server.listen(PORT, '0.0.0.0', () => {
    console.log(`Server running at http://localhost:${PORT}/`);
    console.log(`You can access the dashboard at http://localhost:${PORT}`);
});
