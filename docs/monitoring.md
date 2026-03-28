# Monitoring and Observability Guide

## Overview

The Semantic Caching Research Agent provides comprehensive monitoring capabilities through Langfuse integration, built-in metrics, and performance analytics. This guide covers setup, configuration, and best practices for monitoring your deployment.

## Langfuse Integration

### Setup and Configuration

1. **Create Langfuse Account**
   - Sign up at [Langfuse Cloud](https://cloud.langfuse.com) or deploy self-hosted
   - Create a new project
   - Generate API keys (public and secret)

2. **Environment Configuration**
   ```bash
   # .env file
   LANGFUSE_ENABLED=true
   LANGFUSE_PUBLIC_KEY=pk_your_public_key_here
   LANGFUSE_SECRET_KEY=sk_your_secret_key_here
   LANGFUSE_HOST=https://cloud.langfuse.com
   ```

3. **Self-Hosted Langfuse**
   ```yaml
   # docker-compose.yml addition
   langfuse:
     image: langfuse/langfuse:latest
     ports:
       - "3000:3000"
     environment:
       - DATABASE_URL=postgresql://user:pass@postgres:5432/langfuse
       - NEXTAUTH_SECRET=your-secret
       - SALT=your-salt
     depends_on:
       - postgres
   
   postgres:
     image: postgres:15
     environment:
       - POSTGRES_DB=langfuse
       - POSTGRES_USER=user
       - POSTGRES_PASSWORD=pass
     volumes:
       - postgres_data:/var/lib/postgresql/data
   ```

### Trace Structure

The system automatically captures:

#### Workflow Traces
- **Trace Name**: First 50 characters of query + timestamp
- **Duration**: Total execution time
- **Status**: Success/Error
- **Metadata**: Query text, cache settings, model configurations

#### Node Spans
Each workflow node creates a span:
- **decompose_question**: Query decomposition timing and results
- **check_cache**: Cache lookup operations and hit/miss status
- **research**: Web research operations and content retrieval
- **evaluate_quality**: Research quality assessment
- **synthesize_response**: Final response generation

#### LLM Observations
All LLM calls are captured with:
- **Prompt**: Full input prompt
- **Response**: Complete model response
- **Tokens**: Input/output token counts
- **Model**: Model name and provider
- **Latency**: Response time
- **Cost**: Estimated cost (if available)

### Viewing Traces

1. **Access Langfuse Dashboard**
   - Navigate to your Langfuse instance
   - Select your project
   - View traces in real-time

2. **Trace Details**
   ```
   Workflow Execution: "What are your security features?" (2024-03-16 14:30:15)
   ├── decompose_question (45ms)
   │   └── LLM Call: llama3.2 (42ms, 150 tokens)
   ├── check_cache (12ms)
   │   ├── Cache Check: "security compliance standards" (MISS)
   │   └── Cache Check: "API rate limits" (HIT, 0.85 confidence)
   ├── research (2.3s)
   │   └── LLM Call: qwen3 (2.1s, 800 tokens)
   ├── evaluate_quality (180ms)
   │   └── Cross-Encoder: 0.92 quality score
   └── synthesize_response (320ms)
       └── LLM Call: llama3.2 (280ms, 400 tokens)
   ```

## Built-in Analytics

### Performance Metrics

The system tracks comprehensive metrics:

```python
# Metrics structure
{
    "cache_latency": 15.2,           # Cache operations time (ms)
    "research_latency": 2100.5,      # Research time (ms)
    "total_latency": 2800.1,         # Total execution time (ms)
    "cache_hit_rate": 0.67,          # Cache hit percentage
    "llm_calls": {
        "analysis_llm": 2,           # Analysis model calls
        "research_llm": 1,           # Research model calls
        "total": 3
    },
    "execution_path": "decompose → cache → research → synthesize",
    "sub_questions_count": 3,
    "cache_hits_count": 2,
    "research_iterations": 1
}
```

### Cache Analytics

Track caching performance over time:

```python
from agent import analyze_agent_results

# Run multiple queries and analyze
results = []
queries = [
    "What are your security features?",
    "How does pricing work?", 
    "What integrations do you support?"
]

for query in queries:
    result = run_agent(agent, query)
    results.append(result)

# Generate analytics
fig = analyze_agent_results(results)
fig.show()  # Display performance charts
```

### Gradio Dashboard

The built-in Gradio interface provides real-time monitoring:

1. **Performance Tab**: Live metrics and charts
2. **Cache Analysis**: Hit rates and efficiency trends
3. **Cost Tracking**: Token usage and estimated costs
4. **Query History**: Recent queries and responses

## Custom Monitoring

### Prometheus Metrics

Add Prometheus monitoring:

```python
# monitoring/prometheus.py
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import time

# Define metrics
QUERIES_TOTAL = Counter('semantic_cache_queries_total', 
                       'Total queries processed', 
                       ['cache_status'])

QUERY_DURATION = Histogram('semantic_cache_query_duration_seconds',
                          'Time spent processing queries',
                          ['operation'])

CACHE_HIT_RATE = Gauge('semantic_cache_hit_rate', 
                      'Current cache hit rate')

LLM_CALLS_TOTAL = Counter('semantic_cache_llm_calls_total',
                         'Total LLM API calls',
                         ['model', 'role'])

TOKEN_USAGE = Counter('semantic_cache_tokens_total',
                     'Total tokens consumed',
                     ['model', 'type'])  # type: input/output

class MetricsCollector:
    def __init__(self):
        # Start Prometheus metrics server
        start_http_server(9090)
    
    def record_query(self, result):
        """Record metrics from query result"""
        # Query count by cache status
        cache_hits = result.get('cache_hits', {})
        for question, is_hit in cache_hits.items():
            status = 'hit' if is_hit else 'miss'
            QUERIES_TOTAL.labels(cache_status=status).inc()
        
        # Query duration
        total_latency = float(result.get('total_latency', '0ms').replace('ms', ''))
        QUERY_DURATION.labels(operation='total').observe(total_latency / 1000)
        
        # Cache hit rate
        if cache_hits:
            hit_rate = sum(cache_hits.values()) / len(cache_hits)
            CACHE_HIT_RATE.set(hit_rate)
        
        # LLM calls
        llm_calls = result.get('llm_calls', {})
        for model, count in llm_calls.items():
            LLM_CALLS_TOTAL.labels(model=model, role='analysis').inc(count)

# Usage
metrics = MetricsCollector()

# In your agent execution
result = run_agent(agent, query)
metrics.record_query(result)
```

### Grafana Dashboard

Create a Grafana dashboard for visualization:

```json
{
  "dashboard": {
    "title": "Semantic Caching Agent",
    "panels": [
      {
        "title": "Query Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(semantic_cache_queries_total[5m])",
            "legendFormat": "{{cache_status}}"
          }
        ]
      },
      {
        "title": "Cache Hit Rate",
        "type": "singlestat",
        "targets": [
          {
            "expr": "semantic_cache_hit_rate"
          }
        ]
      },
      {
        "title": "Response Time",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, semantic_cache_query_duration_seconds_bucket)",
            "legendFormat": "95th percentile"
          }
        ]
      },
      {
        "title": "LLM Usage",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(semantic_cache_llm_calls_total[5m])",
            "legendFormat": "{{model}}"
          }
        ]
      }
    ]
  }
}
```

## Alerting

### Langfuse Alerts

Set up alerts in Langfuse for:
- High error rates
- Unusual latency spikes
- Cost thresholds
- Low cache hit rates

### Prometheus Alerts

```yaml
# alerts.yml
groups:
  - name: semantic_cache_alerts
    rules:
      - alert: HighErrorRate
        expr: rate(semantic_cache_queries_total{status="error"}[5m]) > 0.1
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "High error rate in semantic cache agent"
          
      - alert: LowCacheHitRate
        expr: semantic_cache_hit_rate < 0.3
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Cache hit rate below threshold"
          
      - alert: HighLatency
        expr: histogram_quantile(0.95, semantic_cache_query_duration_seconds_bucket) > 10
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "High query latency detected"
```

### Email/Slack Notifications

```python
# alerting.py
import smtplib
import requests
from email.mime.text import MIMEText

class AlertManager:
    def __init__(self, smtp_config=None, slack_webhook=None):
        self.smtp_config = smtp_config
        self.slack_webhook = slack_webhook
    
    def send_alert(self, title, message, severity="warning"):
        if self.smtp_config:
            self._send_email(title, message, severity)
        
        if self.slack_webhook:
            self._send_slack(title, message, severity)
    
    def _send_email(self, title, message, severity):
        msg = MIMEText(f"{title}\n\n{message}")
        msg['Subject'] = f"[{severity.upper()}] Semantic Cache Alert"
        msg['From'] = self.smtp_config['from']
        msg['To'] = self.smtp_config['to']
        
        with smtplib.SMTP(self.smtp_config['server']) as server:
            server.send_message(msg)
    
    def _send_slack(self, title, message, severity):
        color = {"warning": "warning", "critical": "danger"}.get(severity, "good")
        
        payload = {
            "attachments": [{
                "color": color,
                "title": title,
                "text": message,
                "footer": "Semantic Cache Agent"
            }]
        }
        
        requests.post(self.slack_webhook, json=payload)

# Usage
alerter = AlertManager(
    smtp_config={
        'server': 'smtp.gmail.com',
        'from': 'alerts@yourcompany.com',
        'to': 'team@yourcompany.com'
    },
    slack_webhook='https://hooks.slack.com/services/...'
)

# Monitor and alert
def monitor_performance(result):
    metrics = result.get('metrics', {})
    
    # Check cache hit rate
    cache_hits = result.get('cache_hits', {})
    if cache_hits:
        hit_rate = sum(cache_hits.values()) / len(cache_hits)
        if hit_rate < 0.3:
            alerter.send_alert(
                "Low Cache Hit Rate",
                f"Cache hit rate dropped to {hit_rate:.1%}",
                "warning"
            )
    
    # Check latency
    latency = float(result.get('total_latency', '0ms').replace('ms', ''))
    if latency > 10000:  # 10 seconds
        alerter.send_alert(
            "High Query Latency",
            f"Query took {latency:.0f}ms to complete",
            "critical"
        )
```

## Log Analysis

### Structured Logging

```python
# logging_config.py
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # Add extra fields if present
        if hasattr(record, 'query'):
            log_entry['query'] = record.query
        if hasattr(record, 'cache_hit'):
            log_entry['cache_hit'] = record.cache_hit
        if hasattr(record, 'latency'):
            log_entry['latency'] = record.latency
            
        return json.dumps(log_entry)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('/var/log/semantic-cache.json')
    ]
)

# Get logger with JSON formatter
logger = logging.getLogger('semantic_cache')
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)

# Usage in application
logger.info("Query processed", extra={
    'query': query,
    'cache_hit': is_cache_hit,
    'latency': latency_ms
})
```

### ELK Stack Integration

```yaml
# docker-compose.yml for ELK stack
services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.5.0
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
    ports:
      - "9200:9200"
    volumes:
      - es_data:/usr/share/elasticsearch/data

  logstash:
    image: docker.elastic.co/logstash/logstash:8.5.0
    volumes:
      - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf
    depends_on:
      - elasticsearch

  kibana:
    image: docker.elastic.co/kibana/kibana:8.5.0
    ports:
      - "5601:5601"
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
    depends_on:
      - elasticsearch

  filebeat:
    image: docker.elastic.co/beats/filebeat:8.5.0
    volumes:
      - ./filebeat.yml:/usr/share/filebeat/filebeat.yml
      - /var/log:/var/log:ro
    depends_on:
      - logstash
```

## Performance Monitoring

### Resource Usage Tracking

```python
# performance.py
import psutil
import time
from threading import Thread

class ResourceMonitor:
    def __init__(self, interval=60):
        self.interval = interval
        self.running = False
        
    def start(self):
        self.running = True
        Thread(target=self._monitor_loop, daemon=True).start()
        
    def stop(self):
        self.running = False
        
    def _monitor_loop(self):
        while self.running:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_used = memory.used / (1024**3)  # GB
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            
            # Log metrics
            logger.info("Resource usage", extra={
                'cpu_percent': cpu_percent,
                'memory_percent': memory_percent,
                'memory_used_gb': memory_used,
                'disk_percent': disk_percent
            })
            
            time.sleep(self.interval)

# Start monitoring
monitor = ResourceMonitor(interval=30)
monitor.start()
```

### Database Performance

```python
# redis_monitoring.py
import redis
import time

class RedisMonitor:
    def __init__(self, redis_client):
        self.redis_client = redis_client
        
    def get_stats(self):
        info = self.redis_client.info()
        
        return {
            'connected_clients': info['connected_clients'],
            'used_memory': info['used_memory'],
            'used_memory_human': info['used_memory_human'],
            'keyspace_hits': info['keyspace_hits'],
            'keyspace_misses': info['keyspace_misses'],
            'hit_rate': info['keyspace_hits'] / (info['keyspace_hits'] + info['keyspace_misses']) if (info['keyspace_hits'] + info['keyspace_misses']) > 0 else 0,
            'total_commands_processed': info['total_commands_processed'],
            'instantaneous_ops_per_sec': info['instantaneous_ops_per_sec']
        }
        
    def monitor_performance(self, duration=300):  # 5 minutes
        start_time = time.time()
        
        while time.time() - start_time < duration:
            stats = self.get_stats()
            logger.info("Redis performance", extra=stats)
            time.sleep(30)

# Usage
redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)
redis_monitor = RedisMonitor(redis_client)
redis_monitor.monitor_performance()
```

## Best Practices

### Monitoring Strategy

1. **Layer your monitoring**:
   - Application metrics (Langfuse)
   - Infrastructure metrics (Prometheus)
   - Log analysis (ELK stack)
   - Business metrics (custom dashboards)

2. **Set meaningful thresholds**:
   - Cache hit rate > 60%
   - Query latency < 5 seconds
   - Error rate < 1%
   - Memory usage < 80%

3. **Monitor trends, not just current values**:
   - Track cache hit rate over time
   - Monitor query complexity trends
   - Analyze cost patterns

### Alert Fatigue Prevention

1. **Use alert hierarchies**:
   - Info: Cache hit rate drops below 70%
   - Warning: Cache hit rate drops below 50%
   - Critical: System errors > 5%

2. **Implement alert suppression**:
   - Don't alert on known maintenance windows
   - Suppress duplicate alerts
   - Use escalation policies

3. **Regular alert review**:
   - Weekly review of alert effectiveness
   - Adjust thresholds based on historical data
   - Remove obsolete alerts

### Cost Monitoring

```python
# cost_tracking.py
class CostTracker:
    def __init__(self):
        # Model costs per 1K tokens (example prices)
        self.model_costs = {
            'gpt-4o': {'input': 0.005, 'output': 0.015},
            'gpt-4o-mini': {'input': 0.00015, 'output': 0.0006},
            'claude-3-sonnet': {'input': 0.003, 'output': 0.015}
        }
        
    def calculate_cost(self, model, input_tokens, output_tokens):
        if model not in self.model_costs:
            return 0
            
        costs = self.model_costs[model]
        input_cost = (input_tokens / 1000) * costs['input']
        output_cost = (output_tokens / 1000) * costs['output']
        
        return input_cost + output_cost
        
    def track_query_cost(self, result):
        total_cost = 0
        
        # Extract token usage from Langfuse traces
        # This would integrate with your Langfuse data
        
        logger.info("Query cost", extra={
            'total_cost': total_cost,
            'query': result['original_query']
        })
        
        return total_cost

cost_tracker = CostTracker()
```

This comprehensive monitoring setup ensures you have full visibility into your semantic caching agent's performance, costs, and reliability.