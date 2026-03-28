# Deployment Guide

## Overview

This guide covers deploying the Semantic Caching Research Agent in various environments, from local development to production cloud deployments.

## Prerequisites

- Docker and Docker Compose
- Python 3.11+
- Redis server access
- Required API keys (Tavily, OpenAI, etc.)

## Local Development Deployment

### Quick Start with Docker Compose

1. **Clone and setup**
   ```bash
   git clone <repository-url>
   cd semantic-caching-research-agent
   cp .env.example .env
   ```

2. **Configure environment**
   ```bash
   # Edit .env with your API keys
   TAVILY_API_KEY=your_tavily_key
   OPENAI_API_KEY=your_openai_key
   LANGFUSE_ENABLED=true
   LANGFUSE_PUBLIC_KEY=pk_your_key
   LANGFUSE_SECRET_KEY=sk_your_key
   ```

3. **Start services**
   ```bash
   docker-compose up -d
   ```

4. **Verify deployment**
   ```bash
   # Check services
   docker-compose ps
   
   # Test Redis
   docker-compose exec redis redis-cli ping
   
   # Check logs
   docker-compose logs -f
   ```

### Manual Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start Redis**
   ```bash
   docker run -d -p 6379:6379 --name redis redis:8.0.3
   ```

3. **Configure Ollama (if using local models)**
   ```bash
   # Install Ollama
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # Pull required models
   ollama pull llama3.2
   ollama pull qwen3:4b
   ```

4. **Run the application**
   ```bash
   python -m agent.demo
   ```

## Production Deployment

### Docker Compose Production Setup

1. **Production docker-compose.yml**
   ```yaml
   version: '3.8'
   
   services:
     redis:
       image: redis:8.0.3
       ports:
         - "6379:6379"
       command: ["redis-server", "--save", "60", "1", "--loglevel", "warning"]
       volumes:
         - redis_data:/data
       restart: unless-stopped
       deploy:
         resources:
           limits:
             memory: 1G
             cpus: '0.5'
   
     app:
       build: .
       ports:
         - "8080:8080"
       environment:
         - REDIS_URL=redis://redis:6379
         - GRADIO_SERVER_PORT=8080
       env_file:
         - .env
       depends_on:
         - redis
       restart: unless-stopped
       deploy:
         resources:
           limits:
             memory: 4G
             cpus: '2.0'
   
     litellm:
       image: ghcr.io/berriai/litellm:main-latest
       ports:
         - "4000:4000"
       volumes:
         - ./llm.yaml:/app/config.yaml
       command: ["--config", "/app/config.yaml", "--port", "4000"]
       env_file:
         - .env
       depends_on:
         - redis
       restart: unless-stopped
       deploy:
         resources:
           limits:
             memory: 2G
             cpus: '1.0'
   
   volumes:
     redis_data:
   ```

2. **Production Dockerfile**
   ```dockerfile
   FROM python:3.11-slim
   
   WORKDIR /app
   
   # Install system dependencies
   RUN apt-get update && apt-get install -y \
       build-essential \
       curl \
       && rm -rf /var/lib/apt/lists/*
   
   # Install Python dependencies
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   # Copy application code
   COPY . .
   
   # Create non-root user
   RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
   USER appuser
   
   # Health check
   HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
     CMD curl -f http://localhost:8080/health || exit 1
   
   EXPOSE 8080
   
   CMD ["python", "-m", "agent.demo", "--host", "0.0.0.0", "--port", "8080"]
   ```

### Cloud Deployment Options

#### AWS Deployment

1. **Using AWS ECS with Fargate**
   ```yaml
   # ecs-task-definition.json
   {
     "family": "semantic-caching-agent",
     "networkMode": "awsvpc",
     "requiresCompatibilities": ["FARGATE"],
     "cpu": "1024",
     "memory": "2048",
     "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
     "containerDefinitions": [
       {
         "name": "app",
         "image": "your-registry/semantic-caching-agent:latest",
         "portMappings": [
           {
             "containerPort": 8080,
             "protocol": "tcp"
           }
         ],
         "environment": [
           {
             "name": "REDIS_URL",
             "value": "redis://your-elasticache-endpoint:6379"
           }
         ],
         "secrets": [
           {
             "name": "OPENAI_API_KEY",
             "valueFrom": "arn:aws:secretsmanager:region:account:secret:openai-key"
           }
         ],
         "logConfiguration": {
           "logDriver": "awslogs",
           "options": {
             "awslogs-group": "/ecs/semantic-caching-agent",
             "awslogs-region": "us-east-1",
             "awslogs-stream-prefix": "ecs"
           }
         }
       }
     ]
   }
   ```

2. **Using AWS ElastiCache for Redis**
   ```bash
   # Create ElastiCache cluster
   aws elasticache create-cache-cluster \
     --cache-cluster-id semantic-cache \
     --engine redis \
     --cache-node-type cache.t3.micro \
     --num-cache-nodes 1
   ```

#### Google Cloud Platform

1. **Using Cloud Run**
   ```yaml
   # cloudbuild.yaml
   steps:
   - name: 'gcr.io/cloud-builders/docker'
     args: ['build', '-t', 'gcr.io/$PROJECT_ID/semantic-caching-agent', '.']
   - name: 'gcr.io/cloud-builders/docker'
     args: ['push', 'gcr.io/$PROJECT_ID/semantic-caching-agent']
   - name: 'gcr.io/cloud-builders/gcloud'
     args:
     - 'run'
     - 'deploy'
     - 'semantic-caching-agent'
     - '--image'
     - 'gcr.io/$PROJECT_ID/semantic-caching-agent'
     - '--platform'
     - 'managed'
     - '--region'
     - 'us-central1'
     - '--allow-unauthenticated'
   ```

2. **Deploy command**
   ```bash
   gcloud builds submit --config cloudbuild.yaml
   ```

#### Azure Container Instances

```bash
# Create resource group
az group create --name semantic-caching-rg --location eastus

# Create container instance
az container create \
  --resource-group semantic-caching-rg \
  --name semantic-caching-agent \
  --image your-registry/semantic-caching-agent:latest \
  --dns-name-label semantic-caching-unique \
  --ports 8080 \
  --environment-variables \
    REDIS_URL=redis://your-redis-host:6379 \
  --secure-environment-variables \
    OPENAI_API_KEY=your-key \
    TAVILY_API_KEY=your-key
```

### Kubernetes Deployment

1. **Namespace and ConfigMap**
   ```yaml
   # namespace.yaml
   apiVersion: v1
   kind: Namespace
   metadata:
     name: semantic-caching
   
   ---
   # configmap.yaml
   apiVersion: v1
   kind: ConfigMap
   metadata:
     name: app-config
     namespace: semantic-caching
   data:
     REDIS_URL: "redis://redis-service:6379"
     LOG_LEVEL: "INFO"
     GRADIO_SERVER_PORT: "8080"
   ```

2. **Secrets**
   ```yaml
   # secrets.yaml
   apiVersion: v1
   kind: Secret
   metadata:
     name: api-keys
     namespace: semantic-caching
   type: Opaque
   data:
     OPENAI_API_KEY: <base64-encoded-key>
     TAVILY_API_KEY: <base64-encoded-key>
     LANGFUSE_PUBLIC_KEY: <base64-encoded-key>
     LANGFUSE_SECRET_KEY: <base64-encoded-key>
   ```

3. **Redis Deployment**
   ```yaml
   # redis-deployment.yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: redis
     namespace: semantic-caching
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: redis
     template:
       metadata:
         labels:
           app: redis
       spec:
         containers:
         - name: redis
           image: redis:8.0.3
           ports:
           - containerPort: 6379
           resources:
             requests:
               memory: "256Mi"
               cpu: "250m"
             limits:
               memory: "512Mi"
               cpu: "500m"
   
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: redis-service
     namespace: semantic-caching
   spec:
     selector:
       app: redis
     ports:
     - port: 6379
       targetPort: 6379
   ```

4. **Application Deployment**
   ```yaml
   # app-deployment.yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: semantic-caching-agent
     namespace: semantic-caching
   spec:
     replicas: 2
     selector:
       matchLabels:
         app: semantic-caching-agent
     template:
       metadata:
         labels:
           app: semantic-caching-agent
       spec:
         containers:
         - name: app
           image: your-registry/semantic-caching-agent:latest
           ports:
           - containerPort: 8080
           envFrom:
           - configMapRef:
               name: app-config
           - secretRef:
               name: api-keys
           resources:
             requests:
               memory: "1Gi"
               cpu: "500m"
             limits:
               memory: "2Gi"
               cpu: "1000m"
           livenessProbe:
             httpGet:
               path: /health
               port: 8080
             initialDelaySeconds: 30
             periodSeconds: 10
           readinessProbe:
             httpGet:
               path: /health
               port: 8080
             initialDelaySeconds: 5
             periodSeconds: 5
   
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: app-service
     namespace: semantic-caching
   spec:
     selector:
       app: semantic-caching-agent
     ports:
     - port: 80
       targetPort: 8080
     type: LoadBalancer
   ```

5. **Deploy to Kubernetes**
   ```bash
   kubectl apply -f namespace.yaml
   kubectl apply -f configmap.yaml
   kubectl apply -f secrets.yaml
   kubectl apply -f redis-deployment.yaml
   kubectl apply -f app-deployment.yaml
   ```

## Environment-Specific Configuration

### Development Environment

```yaml
# llm.yaml for development
model_list:
  - model_name: llama3.2
    litellm_params:
      model: ollama/llama3.2
      api_base: http://localhost:11434

evaluator:
  type: cross_encoder
  cross_encoder:
    threshold: 0.6  # Lower threshold for testing
    device: cpu
```

### Staging Environment

```yaml
# llm.yaml for staging
model_list:
  - model_name: gpt-4o-mini
    litellm_params:
      model: gpt-4o-mini
      api_key: os.environ/OPENAI_API_KEY

evaluator:
  type: cross_encoder
  cross_encoder:
    threshold: 0.7  # Balanced threshold
    device: auto
```

### Production Environment

```yaml
# llm.yaml for production
model_list:
  - model_name: gpt-4o-mini
    litellm_params:
      model: gpt-4o-mini
      api_key: os.environ/OPENAI_API_KEY
      temperature: 0.1
      
  - model_name: gpt-4o
    litellm_params:
      model: gpt-4o
      api_key: os.environ/OPENAI_API_KEY
      temperature: 0.2

role_aliases:
  analysis_model: gpt-4o-mini
  research_model: gpt-4o
  evaluator_model: gpt-4o-mini

evaluator:
  type: cross_encoder
  cross_encoder:
    model: Alibaba-NLP/gte-reranker-modernbert-base
    threshold: 0.75  # Production threshold
    device: cuda
    batch_size: 64
```

## Monitoring and Observability

### Health Checks

Add health check endpoint to your application:

```python
# Add to demo.py or create separate health.py
from fastapi import FastAPI
import redis

app = FastAPI()

@app.get("/health")
async def health_check():
    try:
        # Check Redis connection
        redis_client = redis.Redis(host='localhost', port=6379)
        redis_client.ping()
        
        return {
            "status": "healthy",
            "redis": "connected",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }
```

### Logging Configuration

```yaml
# logging.yaml
version: 1
formatters:
  default:
    format: '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
handlers:
  console:
    class: logging.StreamHandler
    level: INFO
    formatter: default
    stream: ext://sys.stdout
  file:
    class: logging.FileHandler
    level: DEBUG
    formatter: default
    filename: /var/log/semantic-caching.log
loggers:
  agent:
    level: INFO
    handlers: [console, file]
  cache:
    level: INFO
    handlers: [console, file]
root:
  level: INFO
  handlers: [console]
```

### Metrics Collection

```python
# metrics.py
from prometheus_client import Counter, Histogram, Gauge, start_http_server

# Define metrics
QUERY_COUNTER = Counter('queries_total', 'Total queries processed')
CACHE_HIT_COUNTER = Counter('cache_hits_total', 'Total cache hits')
QUERY_DURATION = Histogram('query_duration_seconds', 'Query processing time')
ACTIVE_QUERIES = Gauge('active_queries', 'Currently active queries')

# Start metrics server
start_http_server(9090)
```

## Security Considerations

### API Key Management

1. **Use environment variables or secrets management**
   ```bash
   # Never commit API keys to version control
   export OPENAI_API_KEY="sk-..."
   export TAVILY_API_KEY="tvly-..."
   ```

2. **Use cloud secrets management**
   - AWS Secrets Manager
   - Google Secret Manager
   - Azure Key Vault
   - Kubernetes Secrets

### Network Security

1. **Use HTTPS in production**
   ```nginx
   # nginx.conf
   server {
       listen 443 ssl;
       server_name your-domain.com;
       
       ssl_certificate /path/to/certificate.crt;
       ssl_certificate_key /path/to/private.key;
       
       location / {
           proxy_pass http://localhost:8080;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

2. **Restrict Redis access**
   ```bash
   # Redis configuration
   bind 127.0.0.1
   requirepass your-redis-password
   ```

### Container Security

```dockerfile
# Security-hardened Dockerfile
FROM python:3.11-slim

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Install security updates
RUN apt-get update && apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Set working directory and permissions
WORKDIR /app
COPY --chown=appuser:appuser . .

# Switch to non-root user
USER appuser

# Run application
CMD ["python", "-m", "agent.demo"]
```

## Performance Optimization

### Resource Allocation

```yaml
# Production resource limits
services:
  app:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          cpus: '1.0'
          memory: 2G
```

### Caching Strategy

1. **Redis optimization**
   ```bash
   # Redis configuration for production
   maxmemory 2gb
   maxmemory-policy allkeys-lru
   save 900 1
   save 300 10
   save 60 10000
   ```

2. **Application-level caching**
   ```python
   # Cache model instances
   from functools import lru_cache
   
   @lru_cache(maxsize=10)
   def get_cached_model(model_name):
       return get_model_for_role(model_name)
   ```

## Troubleshooting

### Common Deployment Issues

1. **Container startup failures**
   ```bash
   # Check logs
   docker-compose logs app
   
   # Debug container
   docker-compose exec app /bin/bash
   ```

2. **Redis connection issues**
   ```bash
   # Test Redis connectivity
   docker-compose exec redis redis-cli ping
   
   # Check network
   docker network ls
   docker network inspect <network-name>
   ```

3. **Memory issues**
   ```bash
   # Monitor memory usage
   docker stats
   
   # Adjust memory limits
   # In docker-compose.yml
   deploy:
     resources:
       limits:
         memory: 8G
   ```

### Monitoring Commands

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f app

# Monitor resource usage
docker stats

# Check Redis status
docker-compose exec redis redis-cli info

# Test application health
curl http://localhost:8080/health
```