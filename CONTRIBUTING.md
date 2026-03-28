# Contributing to Semantic Caching Research Agent

Thank you for your interest in contributing to the Semantic Caching Research Agent! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Ways to Contribute

1. **Bug Reports**: Report issues you encounter
2. **Feature Requests**: Suggest new features or improvements
3. **Code Contributions**: Submit bug fixes or new features
4. **Documentation**: Improve documentation, examples, or tutorials
5. **Testing**: Help test new features and report results
6. **Community Support**: Help other users in discussions

### Getting Started

1. **Fork the Repository**
   ```bash
   git clone https://github.com/your-username/semantic-caching-research-agent.git
   cd semantic-caching-research-agent
   ```

2. **Set Up Development Environment**
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # If exists
   
   # Install pre-commit hooks
   pre-commit install
   ```

3. **Start Redis for Testing**
   ```bash
   docker run -d -p 6379:6379 redis:8.0.3
   ```

4. **Run Tests**
   ```bash
   python -m pytest tests/
   python test.py  # Basic functionality test
   ```

## 🐛 Bug Reports

### Before Submitting a Bug Report

1. **Check existing issues** to avoid duplicates
2. **Update to the latest version** and test again
3. **Gather relevant information**:
   - Python version
   - Operating system
   - Redis version
   - Relevant configuration files
   - Error messages and stack traces

### Bug Report Template

```markdown
## Bug Description
A clear description of what the bug is.

## Steps to Reproduce
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

## Expected Behavior
What you expected to happen.

## Actual Behavior
What actually happened.

## Environment
- OS: [e.g., Ubuntu 20.04, Windows 10, macOS 12.0]
- Python Version: [e.g., 3.11.0]
- Redis Version: [e.g., 8.0.3]
- Package Version: [e.g., 1.0.0]

## Configuration
```yaml
# Relevant parts of llm.yaml or other config files
```

## Logs
```
# Relevant log output
```

## Additional Context
Any other context about the problem.
```

## 💡 Feature Requests

### Before Submitting a Feature Request

1. **Check existing feature requests** to avoid duplicates
2. **Consider the scope**: Does this fit the project's goals?
3. **Think about implementation**: How might this work?

### Feature Request Template

```markdown
## Feature Description
A clear description of the feature you'd like to see.

## Problem Statement
What problem does this feature solve?

## Proposed Solution
How do you envision this feature working?

## Alternative Solutions
Any alternative approaches you've considered.

## Use Cases
Specific scenarios where this feature would be helpful.

## Implementation Ideas
Any thoughts on how this might be implemented.
```

## 🔧 Code Contributions

### Development Workflow

1. **Create a Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b bugfix/issue-number
   ```

2. **Make Your Changes**
   - Follow the coding standards (see below)
   - Add tests for new functionality
   - Update documentation as needed
   - Ensure all tests pass

3. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "feat: add semantic cache threshold optimization"
   ```

4. **Push and Create Pull Request**
   ```bash
   git push origin feature/your-feature-name
   ```

### Coding Standards

#### Python Code Style

- **PEP 8**: Follow Python's official style guide
- **Type Hints**: Use type hints for function parameters and return values
- **Docstrings**: Use Google-style docstrings for all public functions
- **Line Length**: Maximum 100 characters per line
- **Imports**: Use absolute imports, group imports logically

#### Example Code Style

```python
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


def process_cache_result(
    query: str, 
    cache_result: Optional[str], 
    confidence: float
) -> Tuple[bool, str]:
    """
    Process a cache lookup result and determine if it should be used.
    
    Args:
        query: The original user query
        cache_result: The cached response, if any
        confidence: Confidence score from the cache evaluator
        
    Returns:
        Tuple of (should_use_cache, processed_result)
        
    Raises:
        ValueError: If confidence is not between 0 and 1
    """
    if not 0 <= confidence <= 1:
        raise ValueError(f"Confidence must be between 0 and 1, got {confidence}")
    
    if cache_result is None:
        logger.debug(f"No cache result for query: {query[:50]}...")
        return False, ""
    
    # Process the cached result
    processed_result = cache_result.strip()
    should_use = confidence > 0.7  # Default threshold
    
    logger.info(
        f"Cache result processed: confidence={confidence:.3f}, "
        f"use_cache={should_use}"
    )
    
    return should_use, processed_result
```

#### Configuration Files

- **YAML**: Use consistent indentation (2 spaces)
- **Comments**: Add explanatory comments for complex configurations
- **Validation**: Ensure configurations are validated

#### Documentation

- **README**: Keep the main README up to date
- **API Docs**: Document all public APIs
- **Examples**: Provide working examples for new features
- **Inline Comments**: Use sparingly, focus on "why" not "what"

### Testing

#### Test Structure

```
tests/
├── unit/
│   ├── test_cache.py
│   ├── test_evaluator.py
│   └── test_agent.py
├── integration/
│   ├── test_workflow.py
│   └── test_redis.py
└── fixtures/
    ├── sample_queries.py
    └── mock_responses.py
```

#### Writing Tests

```python
import pytest
from unittest.mock import Mock, patch
from cache.evaluator import CacheEvaluator


class TestCacheEvaluator:
    """Test suite for CacheEvaluator class."""
    
    @pytest.fixture
    def mock_redis(self):
        """Mock Redis client for testing."""
        return Mock()
    
    @pytest.fixture
    def evaluator(self, mock_redis):
        """Create CacheEvaluator instance for testing."""
        return CacheEvaluator(mock_redis, threshold=0.7)
    
    def test_cache_hit_above_threshold(self, evaluator, mock_redis):
        """Test cache hit when similarity is above threshold."""
        # Arrange
        mock_redis.get.return_value = "cached response"
        evaluator._calculate_similarity = Mock(return_value=0.8)
        
        # Act
        is_hit, response, confidence = evaluator.check_cache("test query")
        
        # Assert
        assert is_hit is True
        assert response == "cached response"
        assert confidence == 0.8
    
    def test_cache_miss_below_threshold(self, evaluator, mock_redis):
        """Test cache miss when similarity is below threshold."""
        # Arrange
        mock_redis.get.return_value = "cached response"
        evaluator._calculate_similarity = Mock(return_value=0.6)
        
        # Act
        is_hit, response, confidence = evaluator.check_cache("test query")
        
        # Assert
        assert is_hit is False
        assert response == ""
        assert confidence == 0.6
```

#### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=agent --cov=cache

# Run specific test file
pytest tests/unit/test_cache.py

# Run with verbose output
pytest -v

# Run tests matching pattern
pytest -k "test_cache"
```

### Pull Request Guidelines

#### Before Submitting

- [ ] All tests pass
- [ ] Code follows style guidelines
- [ ] Documentation is updated
- [ ] CHANGELOG.md is updated (if applicable)
- [ ] No merge conflicts with main branch

#### Pull Request Template

```markdown
## Description
Brief description of changes made.

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Testing
- [ ] New tests added for new functionality
- [ ] All existing tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows the project's coding standards
- [ ] Self-review of code completed
- [ ] Code is commented, particularly in hard-to-understand areas
- [ ] Documentation has been updated
- [ ] Changes generate no new warnings

## Related Issues
Fixes #(issue number)

## Screenshots (if applicable)
Add screenshots to help explain your changes.
```

## 📚 Documentation Contributions

### Types of Documentation

1. **API Documentation**: Function and class documentation
2. **User Guides**: Step-by-step tutorials
3. **Examples**: Working code examples
4. **Architecture**: System design and architecture docs

### Documentation Standards

- **Clarity**: Write for your intended audience
- **Completeness**: Cover all necessary information
- **Examples**: Include working code examples
- **Accuracy**: Ensure information is correct and up-to-date

### Building Documentation Locally

```bash
# Install documentation dependencies
pip install -r docs/requirements.txt

# Build documentation
cd docs
make html

# Serve documentation locally
python -m http.server 8000 -d _build/html
```

## 🧪 Testing Guidelines

### Test Categories

1. **Unit Tests**: Test individual functions/classes
2. **Integration Tests**: Test component interactions
3. **End-to-End Tests**: Test complete workflows
4. **Performance Tests**: Test system performance

### Test Data

- Use fixtures for consistent test data
- Mock external dependencies (APIs, databases)
- Test both success and failure scenarios
- Include edge cases and boundary conditions

### Performance Testing

```python
import time
import pytest

def test_cache_performance():
    """Test cache lookup performance."""
    evaluator = CacheEvaluator(redis_client)
    
    # Warm up cache
    evaluator.store_cache("test query", "test response")
    
    # Measure performance
    start_time = time.perf_counter()
    for _ in range(100):
        evaluator.check_cache("test query")
    end_time = time.perf_counter()
    
    avg_time = (end_time - start_time) / 100
    assert avg_time < 0.01  # Less than 10ms average
```

## 🚀 Release Process

### Version Numbering

We follow [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

- [ ] All tests pass
- [ ] Documentation is updated
- [ ] CHANGELOG.md is updated
- [ ] Version number is bumped
- [ ] Release notes are prepared
- [ ] Docker images are built and tested

## 🏷️ Commit Message Guidelines

### Format

```
<type>(<scope>): <description>

<body>

<footer>
```

### Types

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting, etc.)
- **refactor**: Code refactoring
- **test**: Adding or updating tests
- **chore**: Maintenance tasks

### Examples

```bash
feat(cache): add threshold optimization for cross-encoder evaluator

Add automatic threshold optimization based on historical performance
data. The system now tracks cache hit rates and adjusts thresholds
to maximize performance while maintaining accuracy.

Closes #123
```

```bash
fix(redis): handle connection timeouts gracefully

Add retry logic and proper error handling for Redis connection
timeouts. The system now continues to operate without caching
when Redis is unavailable.

Fixes #456
```

## 🆘 Getting Help

### Community Support

- **GitHub Discussions**: Ask questions and share ideas
- **Issues**: Report bugs and request features
- **Discord/Slack**: Real-time community chat (if available)

### Development Questions

- Check existing documentation first
- Search closed issues for similar problems
- Provide minimal reproducible examples
- Include relevant configuration and environment details

## 📄 License

By contributing to this project, you agree that your contributions will be licensed under the same license as the project (MIT License).

## 🙏 Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes for significant contributions
- Project documentation

Thank you for contributing to the Semantic Caching Research Agent! 🎉