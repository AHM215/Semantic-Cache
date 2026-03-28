# Semantic Caching Research Agent

A sophisticated AI research agent built with LangGraph that implements intelligent semantic caching to optimize performance and reduce costs. The system features query decomposition, intelligent research routing, quality evaluation, and comprehensive monitoring capabilities.

## 🚀 Features

### Core Capabilities
- **Semantic Caching**: Advanced caching system using Redis and vector embeddings to avoid redundant research
- **Intelligent Query Decomposition**: Automatically breaks down complex queries into manageable sub-questions
- **Multi-Model LLM Support**: Configurable LLM routing with support for Ollama, OpenAI, and other providers via LiteLLM
- **Quality Evaluation**: Automated research quality assessment with configurable evaluators
- **Knowledge Base Integration**: Built-in knowledge base management with vector search capabilities

### Advanced Features
- **Langfuse Monitoring**: Complete observability with trace capture, cost tracking, and performance analytics
- **Gradio Web Interface**: Interactive demo interface for testing and visualization
- **Cross-Encoder Evaluation**: High-precision cache candidate validation using modern reranking models
- **Docker Compose Setup**: Production-ready containerized deployment with Redis and LiteLLM
- **Flexible Configuration**: YAML-based configuration for models, evaluators, and system parameters

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Query    │───▶│ Query Decomposer │───▶│  Cache Checker  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
                                                    Cache Hit?
                                                    ┌────┴────┐
                                               Yes  │         │ No
                                                    ▼         ▼
                                            ┌─────────────┐ ┌──────────────┐
                                            │  Use Cache  │ │   Research   │
                                            │   Result    │ │    Agent     │
                                            └─────────────┘ └──────────────┘
                                                    │         │
                                                    │         ▼
                                                    │ ┌──────────────┐
                                                    │ │   Quality    │
                                                    │ │  Evaluator   │
                                                    │ └──────────────┘
                                                    │         │
                                                    ▼         ▼
                                            ┌─────────────────────┐
                                            │   Response          │
                                            │   Synthesizer       │
                                            └─────────────────────┘
```

## 🛠️ Installation

### Prerequisites
- Python 3.11+
- Redis server
- Docker and Docker Compose (optional)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd semantic-caching-research-agent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Redis**
   ```bash
   # Using Docker
   docker run -d -p 6379:6379 redis:8.0.3
   
   # Or using Docker Compose
   docker-compose up -d redis
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

5. **Configure LLM models**
   ```bash
   # Edit llm.yaml to configure your preferred models
   # Default setup uses Ollama with llama3.2 and qwen3
   ```

6. **Run the demo**
   ```bash
   python -m agent.demo
   ```

### Docker Deployment

For a complete production setup:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📖 Usage

### Basic Usage

```python
from agent import initialize_agent, run_agent
from cache import get_evaluator
import redis

# Initialize components
redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)
semantic_cache = get_evaluator("cross_encoder", redis_client)

# Initialize agent
agent = initialize_agent(semantic_cache, knowledge_base_index, embeddings)

# Run a query
result = run_agent(agent, "What are the security features of your platform?")
print(result['final_response'])
```

### Configuration

The system uses `llm.yaml` for model configuration:

```yaml
model_list:
  - model_name: llama3.2
    litellm_params:
      model: ollama/llama3.2
      api_base: http://localhost:11434

role_aliases:
  analysis_model: llama3.2    # Query decomposition, synthesis
  research_model: qwen3       # Research operations
  evaluator_model: gpt-oss-20b # Cache evaluation

evaluator:
  type: cross_encoder
  cross_encoder:
    model: Alibaba-NLP/gte-reranker-modernbert-base
    threshold: 0.7
```

### Environment Variables

```bash
# Langfuse Monitoring (optional)
LANGFUSE_ENABLED=true
LANGFUSE_PUBLIC_KEY=your_public_key
LANGFUSE_SECRET_KEY=your_secret_key
LANGFUSE_HOST=https://cloud.langfuse.com

# API Keys
TAVILY_API_KEY=your_tavily_key
OPENAI_API_KEY=your_openai_key
```

## 🔧 Components

### Cache System
- **Semantic Cache**: Vector-based similarity matching with configurable thresholds
- **Cross-Encoder Evaluator**: High-precision reranking for cache candidate validation
- **LLM Evaluator**: Fallback evaluation using language models
- **Redis Integration**: Persistent storage with vector search capabilities

### Agent Workflow
- **Query Decomposer**: Breaks complex queries into focused sub-questions
- **Research Agent**: Conducts web research using Tavily API
- **Quality Evaluator**: Assesses research quality and determines if re-research is needed
- **Response Synthesizer**: Combines research results into coherent responses

### Monitoring & Analytics
- **Langfuse Integration**: Complete trace capture with timing and cost analysis
- **Performance Metrics**: Cache hit rates, latency tracking, and LLM usage statistics
- **Gradio Dashboard**: Interactive interface with real-time performance visualization

## 📊 Performance

The semantic caching system provides significant performance improvements:

- **Cache Hit Rates**: Typically 60-80% for related queries
- **Latency Reduction**: 5-10x faster for cached responses
- **Cost Savings**: Proportional to cache hit rate (60-80% cost reduction)
- **Progressive Learning**: Cache effectiveness improves over time

## 🧪 Testing

```bash
# Run basic tests
python test.py

# Run with specific configuration
python -c "from test import *; test_workflow()"

# Test cache performance
python -c "from cache.evals import *; run_cache_evaluation()"
```

## 📚 Documentation

- [API Documentation](docs/api.md)
- [Configuration Guide](docs/configuration.md)
- [Deployment Guide](docs/deployment.md)
- [Monitoring Setup](docs/monitoring.md)
- [Contributing Guidelines](CONTRIBUTING.md)

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details on:

- Code style and standards
- Testing requirements
- Pull request process
- Issue reporting

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔗 Related Projects

- [LangGraph](https://github.com/langchain-ai/langgraph) - Framework for building stateful, multi-actor applications
- [LangChain](https://github.com/langchain-ai/langchain) - Building applications with LLMs
- [Langfuse](https://langfuse.com/) - Open source LLM engineering platform
- [Redis](https://redis.io/) - In-memory data structure store

## 📞 Support

- **Issues**: [GitHub Issues](../../issues)
- **Discussions**: [GitHub Discussions](../../discussions)
- **Documentation**: [Project Wiki](../../wiki)

## 🏷️ Tags

`ai` `llm` `langchain` `langgraph` `semantic-caching` `redis` `research-agent` `python` `machine-learning` `nlp`