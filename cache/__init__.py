"""
Cache module for semantic caching with evaluator support.

This module provides semantic caching functionality with configurable
evaluators for cache candidate validation.
"""

from cache.evaluator import CacheEvaluator, get_evaluator

__all__ = [
    "CacheEvaluator",
    "get_evaluator",
]
