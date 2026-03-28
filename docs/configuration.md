# Configuration Guide

## Overview

The Semantic Caching Research Agent uses YAML-based configuration for flexible model management, cache evaluation, and system parameters. This guide covers all configuration options and best practices.

## Configuration Files

### Primary Configuration: `llm.yaml`

The main configuration file that defines:
- Available LLM models and their parameters
- Role-to-model mappings
- Cache evaluator settings
- System-wide parameters

### Environment Variables: `.env`

Sensitive configuration like API keys and feature flags.

## LLM Configuration

### Model List Structure

```yaml
model_list:
  - model_name: llama3.2
    litellm_params:
      model: ollama/llama3.2
      api_base: http://localhost:11434
      temperature: 0.1
      
  - model_name: gpt-4
    litellm_params:
      model: gpt-4
      api_key: os.environ/OPENAI_API_KEY
      temperature: 0.2
      max_tokens: 1000
```

### Supported Model Providers

#### Ollama (Local Models)
```yaml
- model_name: llama3.2
  litellm_params:
    model: ollama/llama3.2
    api_base: http://localhost:11434
    temperature: 0.1
```

#### OpenAI
```yaml
- model_name: gpt-4
  litellm_params:
    model: gpt-4
    api_key: os.environ/OPENAI_API_KEY
    temperature: 0.2
    max_tokens: 1000
```

#### OpenRouter (Multiple Providers)
```yaml
- model_name: claude-3-sonnet
  litellm_params:
    model: openrouter/anthropic/claude-3-sonnet
    api_key: os.environ/OPENROUTER_API_KEY
    api_base: https://openrouter.ai/api/v1
```

#### Anthropic
```yaml
- model_name: claude-3-haiku
  litellm_params:
    model: claude-3-haiku-20240307
    api_key: os.environ/ANTHROPIC_API_KEY
```

#### Google (Gemini)
```yaml
- model_name: gemini-pro
  litellm_params:
    model: gemini-pro
    api_key: os.environ/GOOGLE_API_KEY
```

### Role Aliases

Map functional roles to specific models:

```yaml
role_aliases:
  analysis_model: llama3.2      # Query decomposition, response synthesis
  research_model: qwen3         # Web research and content analysis
  evaluator_model: gpt-4-mini   # Cache similarity evaluation
```

#### Role Descriptions

- **analysis_model**: Used for query decomposition and response synthesis. Should be fast and good at structured tasks.
- **research_model**: Handles web research and content analysis. Needs good reasoning and comprehension.
- **evaluator_model**: Evaluates cache similarity when using LLM evaluator. Should be accurate and consistent.

## Cache Evaluator Configuration

### Cross-Encoder Evaluator (Recommended)

```yaml
evaluator:
  type: cross_encoder
  cross_encoder:
    model: Alibaba-NLP/gte-reranker-modernbert-base
    threshold: 0.7  # Similarity threshold (0.0-1.0)
    device: auto   # 'cpu', 'cuda', or 'auto'
    batch_size: 32
```

#### Available Cross-Encoder Models

- `Alibaba-NLP/gte-reranker-modernbert-base` (Recommended)
- `BAAI/bge-reranker-base`
- `BAAI/bge-reranker-large`
- `cross-encoder/ms-marco-MiniLM-L-6-v2`

### LLM Evaluator (Fallback)

```yaml
evaluator:
  type: llm
  llm:
    threshold: 0.8  # Similarity threshold (0.0-1.0)
    batch_size: 5   # Batch size for API calls
    temperature: 0.1
    max_tokens: 100
```

### Threshold Guidelines

| Threshold | Behavior | Use Case |
|-----------|----------|----------|
| 0.5-0.6   | Aggressive caching | Development, testing |
| 0.7-0.8   | Balanced | Production (recommended) |
| 0.8-0.9   | Conservative | High-precision requirements |
| 0.9+      | Very strict | Exact match scenarios |

## Environment Variables

### Required Variables

Create a `.env` file in the project root:

```bash
# Tavily API (for web research)
TAVILY_API_KEY=your_tavily_api_key_here

# OpenAI (if using OpenAI models)
OPENAI_API_KEY=your_openai_api_key_here

# Redis Configuration
REDIS_URL=redis://localhost:6379
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
```

### Optional Variables

```bash
# Langfuse Monitoring
LANGFUSE_ENABLED=true
LANGFUSE_PUBLIC_KEY=pk_your_public_key
LANGFUSE_SECRET_KEY=sk_your_secret_key
LANGFUSE_HOST=https://cloud.langfuse.com

# Additional API Keys
ANTHROPIC_API_KEY=your_anthropic_key
GOOGLE_API_KEY=your_google_key
OPENROUTER_API_KEY=your_openrouter_key

# System Configuration
LOG_LEVEL=INFO
DEBUG_MODE=false
CACHE_ENABLED=true
```

### DeepLearning.AI Environment

If running in DeepLearning.AI environment:

```bash
DLAI_TAVILY_BASE_URL=https://tavily-api.deeplearning.ai
```

## Docker Configuration

### Docker Compose Services

```yaml
services:
  redis:
    image: redis:8.0.3
    ports:
      - "6379:6379"
    command: ["redis-server", "--save", "60", "1", "--loglevel", "warning"]
    volumes:
      - redis_data:/data
    restart: unless-stopped

  litellm:
    image: ghcr.io/berriai/litellm:main-latest
    ports:
      - "4000:4000"
    volumes:
      - ./llm.yaml:/app/config.yaml
    command: ["--config", "/app/config.yaml", "--port", "4000"]
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    depends_on:
      - redis
    restart: unless-stopped
```

### Environment File for Docker

Create `docker.env`:

```bash
OPENAI_API_KEY=your_key_here
TAVILY_API_KEY=your_key_here
LANGFUSE_ENABLED=true
LANGFUSE_PUBLIC_KEY=pk_your_key
LANGFUSE_SECRET_KEY=sk_your_key
```

## Configuration Validation

### Automatic Validation

The system automatically validates:
- YAML syntax and structure
- Required sections presence
- Model name uniqueness
- Role alias references
- Environment variable interpolation

### Manual Validation

Test your configuration:

```python
from test import load_llm_config

try:
    config = load_llm_config("llm.yaml")
    print("✅ Configuration valid")
    print(f"Models: {[m['model_name'] for m in config['model_list']]}")
    print(f"Roles: {list(config['role_aliases'].keys())}")
except Exception as e:
    print(f"❌ Configuration error: {e}")
```

## Performance Tuning

### Model Selection Guidelines

#### Fast Models (Query Decomposition)
- `llama3.2` (Ollama)
- `gpt-4o-mini` (OpenAI)
- `claude-3-haiku` (Anthropic)

#### Capable Models (Research)
- `qwen3:4b` (Ollama)
- `gpt-4o` (OpenAI)
- `claude-3-sonnet` (Anthropic)

#### Evaluation Models
- Cross-encoder (recommended for accuracy)
- `gpt-4o-mini` (for LLM evaluation)

### Cache Optimization

```yaml
# High-performance caching
evaluator:
  type: cross_encoder
  cross_encoder:
    model: Alibaba-NLP/gte-reranker-modernbert-base
    threshold: 0.75  # Balanced threshold
    device: cuda     # Use GPU if available
    batch_size: 64   # Larger batches for throughput
```

### Memory Management

```yaml
# Memory-efficient setup
evaluator:
  type: cross_encoder
  cross_encoder:
    model: cross-encoder/ms-marco-MiniLM-L-6-v2  # Smaller model
    device: cpu
    batch_size: 16
```

## Configuration Examples

### Development Setup

```yaml
model_list:
  - model_name: llama3.2
    litellm_params:
      model: ollama/llama3.2
      api_base: http://localhost:11434

role_aliases:
  analysis_model: llama3.2
  research_model: llama3.2
  evaluator_model: llama3.2

evaluator:
  type: cross_encoder
  cross_encoder:
    model: cross-encoder/ms-marco-MiniLM-L-6-v2
    threshold: 0.6
    device: cpu
```

### Production Setup

```yaml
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
    threshold: 0.75
    device: cuda
```

### Multi-Provider Setup

```yaml
model_list:
  - model_name: claude-haiku
    litellm_params:
      model: claude-3-haiku-20240307
      api_key: os.environ/ANTHROPIC_API_KEY
      
  - model_name: gpt-4o
    litellm_params:
      model: gpt-4o
      api_key: os.environ/OPENAI_API_KEY
      
  - model_name: llama3.2
    litellm_params:
      model: ollama/llama3.2
      api_base: http://localhost:11434

role_aliases:
  analysis_model: claude-haiku
  research_model: gpt-4o
  evaluator_model: llama3.2
```

## Troubleshooting

### Common Issues

#### "Model not found" Error
- Check model name spelling in `model_list`
- Verify role alias references correct model names
- Ensure Ollama models are pulled locally

#### API Key Issues
- Verify environment variables are set correctly
- Check `.env` file is in project root
- Ensure API keys have sufficient credits/permissions

#### Redis Connection Errors
- Verify Redis server is running
- Check `REDIS_URL` environment variable
- Test connection: `redis-cli ping`

#### Langfuse Integration Issues
- Verify all Langfuse environment variables are set
- Check network connectivity to Langfuse host
- Ensure API keys are valid and active

### Debug Mode

Enable debug logging:

```bash
export LOG_LEVEL=DEBUG
export DEBUG_MODE=true
```

### Configuration Testing

```python
# Test model loading
from test import get_model_for_role

try:
    model = get_model_for_role("analysis_model")
    response = model.invoke("Test message")
    print("✅ Model working correctly")
except Exception as e:
    print(f"❌ Model error: {e}")

# Test cache evaluator
from cache import get_evaluator
import redis

redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)
evaluator = get_evaluator("cross_encoder", redis_client)
print("✅ Cache evaluator initialized")
```