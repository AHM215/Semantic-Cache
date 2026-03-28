# API Documentation

## Core Agent Functions

### `initialize_agent(semantic_cache, knowledge_base_index, openai_embeddings)`

Initialize all agent components with required dependencies.

**Parameters:**
- `semantic_cache`: The semantic cache instance (CacheEvaluator)
- `knowledge_base_index`: Redis search index for the knowledge base
- `openai_embeddings`: OpenAI embeddings instance for vector operations

**Returns:** None (initializes global state)

**Example:**
```python
from agent import initialize_agent
from cache import get_evaluator
import redis

redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)
semantic_cache = get_evaluator("cross_encoder", redis_client)
initialize_agent(semantic_cache, knowledge_base_index, embeddings)
```

### `run_agent(agent, query: str, enable_caching: bool = True) -> Dict[str, Any]`

Execute a query through the agentic workflow with comprehensive monitoring.

**Parameters:**
- `agent`: The initialized LangGraph workflow
- `query`: User query string to process
- `enable_caching`: Whether to use semantic caching (default: True)

**Returns:** Dictionary containing:
- `original_query`: The input query
- `sub_questions`: List of decomposed sub-questions
- `sub_answers`: Dictionary mapping sub-questions to answers
- `cache_hits`: Dictionary indicating which questions were cache hits
- `cache_confidences`: Confidence scores for cache matches
- `final_response`: Synthesized final response
- `execution_path`: Sequence of nodes executed
- `total_latency`: Total execution time in milliseconds
- `metrics`: Detailed performance metrics
- `timestamp`: Execution timestamp
- `llm_calls`: Count of LLM calls by type

**Example:**
```python
result = run_agent(agent, "What are your security compliance standards?")
print(f"Response: {result['final_response']}")
print(f"Cache hit rate: {sum(result['cache_hits'].values()) / len(result['cache_hits']):.1%}")
```

## Cache System

### `get_evaluator(evaluator_type: str, redis_client, config_path: str = "llm.yaml") -> CacheEvaluator`

Create a cache evaluator instance based on configuration.

**Parameters:**
- `evaluator_type`: Type of evaluator ("cross_encoder" or "llm")
- `redis_client`: Redis client instance
- `config_path`: Path to configuration file (default: "llm.yaml")

**Returns:** CacheEvaluator instance

**Example:**
```python
from cache import get_evaluator
import redis

redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)
cache_evaluator = get_evaluator("cross_encoder", redis_client)
```

### `CacheEvaluator.check_cache(query: str, threshold: float = None) -> Tuple[bool, str, float]`

Check if a query has a cached response above the similarity threshold.

**Parameters:**
- `query`: Query string to check
- `threshold`: Override default similarity threshold

**Returns:** Tuple of (is_hit, cached_response, confidence_score)

**Example:**
```python
is_hit, response, confidence = cache_evaluator.check_cache("What is your pricing?")
if is_hit:
    print(f"Cache hit with confidence {confidence:.3f}: {response}")
```

### `CacheEvaluator.store_cache(query: str, response: str)`

Store a query-response pair in the cache.

**Parameters:**
- `query`: Query string
- `response`: Response to cache

**Example:**
```python
cache_evaluator.store_cache("What is your pricing?", "Our pricing starts at $99/month...")
```

## Knowledge Base Management

### `KnowledgeBaseManager(redis_client, index_name: str = "knowledge_base")`

Manage knowledge base operations with Redis vector search.

**Parameters:**
- `redis_client`: Redis client instance
- `index_name`: Name of the Redis search index

**Methods:**

#### `add_documents(documents: List[str], embeddings_model)`
Add documents to the knowledge base with vector embeddings.

#### `search(query: str, embeddings_model, k: int = 5) -> List[Dict]`
Search for relevant documents using vector similarity.

**Example:**
```python
from agent.knowledge_base_utils import KnowledgeBaseManager

kb_manager = KnowledgeBaseManager(redis_client)
kb_manager.add_documents(["Document 1 content...", "Document 2 content..."], embeddings_model)
results = kb_manager.search("pricing information", embeddings_model, k=3)
```

## Configuration Management

### `load_llm_config(config_path: str = "llm.yaml") -> dict`

Load and validate LLM configuration from YAML file.

**Parameters:**
- `config_path`: Path to configuration file

**Returns:** Validated configuration dictionary

**Raises:**
- `FileNotFoundError`: If config file doesn't exist
- `ValueError`: If config is invalid

### `get_model_for_role(role: str, config_path: str = "llm.yaml")`

Get a configured LLM model instance for a specific role.

**Parameters:**
- `role`: Role name (e.g., 'analysis_model', 'research_model', 'evaluator_model')
- `config_path`: Path to configuration file

**Returns:** Configured ChatLiteLLM or ChatOllama instance

**Example:**
```python
from test import get_model_for_role

analysis_llm = get_model_for_role("analysis_model")
research_llm = get_model_for_role("research_model")
```

## Monitoring Integration

### `get_langfuse_handler()`

Get Langfuse callback handler for trace monitoring.

**Returns:** LangfuseCallbackHandler instance or None if disabled

**Environment Variables Required:**
- `LANGFUSE_ENABLED=true`
- `LANGFUSE_PUBLIC_KEY`
- `LANGFUSE_SECRET_KEY`
- `LANGFUSE_HOST`

### `format_trace_name(query: str) -> str`

Format a trace name from a user query.

**Parameters:**
- `query`: User query string

**Returns:** Formatted trace name (first 50 chars + timestamp)

## Demo Interface

### `ResearchDemo(workflow_app, semantic_cache, tavily_api_key, redis_url)`

Gradio-based demo interface for the research agent.

**Parameters:**
- `workflow_app`: Initialized LangGraph workflow
- `semantic_cache`: Cache evaluator instance
- `tavily_api_key`: Tavily API key for web research
- `redis_url`: Redis connection URL

**Methods:**

#### `launch(share: bool = False, server_port: int = 7860)`
Launch the Gradio interface.

#### `process_query(query: str, enable_caching: bool) -> Tuple[str, str, str]`
Process a query and return formatted results.

**Example:**
```python
from agent.demo import ResearchDemo

demo = ResearchDemo(workflow_app, semantic_cache, tavily_api_key)
demo.launch(share=True, server_port=8080)
```

## Error Handling

All functions include comprehensive error handling:

- **Configuration Errors**: Invalid YAML, missing required fields
- **Connection Errors**: Redis connection failures, API timeouts
- **Authentication Errors**: Invalid API keys, expired credentials
- **Validation Errors**: Invalid parameters, malformed queries

Errors are logged using Python's logging module and graceful degradation is implemented where possible.

## Type Definitions

### `WorkflowState`

TypedDict defining the agent workflow state:

```python
class WorkflowState(TypedDict):
    original_query: str
    sub_questions: List[str]
    sub_answers: Dict[str, str]
    cache_hits: Dict[str, bool]
    cache_confidences: Dict[str, float]
    cache_enabled: bool
    research_iterations: Dict[str, int]
    max_research_iterations: int
    research_quality_scores: Dict[str, float]
    research_feedback: Dict[str, str]
    current_research_strategy: Dict[str, str]
    final_response: Optional[str]
    execution_path: List[str]
    active_sub_question: Optional[str]
    metrics: Dict[str, Any]
    timestamp: str
    comparison_mode: bool
    llm_calls: Dict[str, int]
```