# Examples

This directory contains practical examples and tutorials for using the Semantic Caching Research Agent.

## 📁 Contents

### `basic_usage.py`
A comprehensive Python script demonstrating:
- System initialization and setup
- Redis connection and cache configuration
- Running queries with semantic caching
- Performance analysis and metrics
- Error handling and troubleshooting

**Usage:**
```bash
python examples/basic_usage.py
```

**Prerequisites:**
- Redis server running on localhost:6379
- Environment variables configured (see `.env.example`)
- Required Python packages installed

### `advanced_usage.ipynb`
An interactive Jupyter notebook covering:
- Cache evaluator comparison (Cross-encoder vs LLM)
- Performance benchmarking and visualization
- Threshold optimization strategies
- Cost analysis and ROI calculations
- Real-world usage simulation
- Advanced monitoring and analytics

**Usage:**
```bash
jupyter notebook examples/advanced_usage.ipynb
```

**Prerequisites:**
- Jupyter notebook environment
- Additional packages: `pandas`, `matplotlib`, `seaborn`, `numpy`
- Redis server with sample data

## 🚀 Quick Start

1. **Setup Environment**
   ```bash
   # Install dependencies
   pip install -r requirements.txt
   
   # Start Redis
   docker run -d -p 6379:6379 redis:8.0.3
   
   # Configure environment
   cp .env.example .env
   # Edit .env with your API keys
   ```

2. **Run Basic Example**
   ```bash
   python examples/basic_usage.py
   ```

3. **Explore Advanced Features**
   ```bash
   jupyter notebook examples/advanced_usage.ipynb
   ```

## 📊 Example Scenarios

### Scenario 1: Customer Support Bot
Simulate a customer support chatbot with common queries:
- Security and compliance questions
- Pricing and billing inquiries
- Integration and API questions
- Support and service queries

**Expected Results:**
- 60-80% cache hit rate after initial queries
- 5-10x faster response times for cached queries
- Significant cost reduction in LLM API calls

### Scenario 2: Enterprise Evaluation
Demonstrate progressive cache building:
- Initial queries populate the cache
- Similar follow-up queries achieve high hit rates
- Complex multi-part questions benefit from sub-query caching

**Expected Results:**
- Progressive improvement in hit rates
- Reduced latency over time
- Cost savings proportional to cache effectiveness

### Scenario 3: Performance Optimization
Compare different configurations:
- Cross-encoder vs LLM evaluators
- Various similarity thresholds
- Different model combinations

**Expected Results:**
- Cross-encoder typically achieves higher accuracy
- Optimal threshold around 0.7-0.75 for most use cases
- Trade-offs between precision and recall

## 🔧 Configuration Examples

### Development Configuration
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

### Production Configuration
```yaml
# llm.yaml for production
model_list:
  - model_name: gpt-4o-mini
    litellm_params:
      model: gpt-4o-mini
      api_key: os.environ/OPENAI_API_KEY

evaluator:
  type: cross_encoder
  cross_encoder:
    model: Alibaba-NLP/gte-reranker-modernbert-base
    threshold: 0.75  # Optimized threshold
    device: cuda
```

## 📈 Performance Benchmarks

Typical performance metrics from examples:

| Metric | Development | Production |
|--------|-------------|------------|
| Cache Hit Rate | 60-70% | 70-85% |
| Query Latency | 50-200ms | 30-100ms |
| Cache Check Time | 10-50ms | 5-20ms |
| Cost Reduction | 60-70% | 70-85% |

## 🛠️ Customization

### Adding Custom Queries
```python
# In basic_usage.py
custom_queries = [
    "Your custom query here",
    "Another domain-specific question",
    # Add more queries...
]
```

### Custom Evaluator Settings
```python
# Custom threshold testing
thresholds = [0.5, 0.6, 0.7, 0.8, 0.9]
for threshold in thresholds:
    evaluator.threshold = threshold
    # Test performance...
```

### Custom Metrics
```python
# Add custom performance tracking
def track_custom_metrics(result):
    custom_metrics = {
        'query_complexity': len(result['sub_questions']),
        'research_depth': result.get('research_iterations', 0),
        'confidence_variance': np.var(list(result['cache_confidences'].values()))
    }
    return custom_metrics
```

## 🔍 Troubleshooting

### Common Issues

1. **Redis Connection Errors**
   ```bash
   # Check Redis status
   docker ps | grep redis
   redis-cli ping
   ```

2. **Model Loading Failures**
   ```bash
   # Verify Ollama models
   ollama list
   ollama pull llama3.2
   ```

3. **API Key Issues**
   ```bash
   # Check environment variables
   echo $OPENAI_API_KEY
   echo $TAVILY_API_KEY
   ```

4. **Import Errors**
   ```bash
   # Verify package installation
   pip list | grep -E "(redis|transformers|sentence-transformers)"
   ```

### Debug Mode

Enable debug logging in examples:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📚 Additional Resources

- [API Documentation](../docs/api.md)
- [Configuration Guide](../docs/configuration.md)
- [Deployment Guide](../docs/deployment.md)
- [Monitoring Setup](../docs/monitoring.md)

## 🤝 Contributing

To contribute new examples:

1. Follow the existing code structure
2. Include comprehensive comments and documentation
3. Add error handling and user-friendly output
4. Test with different configurations
5. Update this README with your example

## 📄 License

These examples are part of the Semantic Caching Research Agent project and are licensed under the MIT License.