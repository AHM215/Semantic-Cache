"""
Unified evaluator interface and factory for cache candidate validation.

This module provides a Protocol-based interface that both CrossEncoder and LLM
evaluators implement, along with a factory function for creating evaluators
based on configuration.
"""

import logging
from typing import Dict, List, Protocol, runtime_checkable

logger = logging.getLogger("evaluator")


@runtime_checkable
class CacheEvaluator(Protocol):
    """Protocol for cache candidate evaluators.
    
    All evaluators must implement the __call__ method to evaluate and filter
    cache candidates based on semantic similarity.
    """
    
    def __call__(self, query: str, candidates: List[Dict]) -> List[Dict]:
        """
        Evaluate and filter cache candidates based on semantic similarity.
        
        Args:
            query: The user's search query
            candidates: List of cache candidate dictionaries, each containing:
                - prompt: str - The cached question/prompt
                - response: str - The cached response
                - vector_distance: float - Initial vector similarity distance
                
        Returns:
            List of validated candidates, each enriched with:
                - reranker_type: str - "cross_encoder" or "llm"
                - reranker_score: float - Similarity score (0.0-1.0)
                - reranker_distance: float - Distance (1.0 - score)
                - reranker_reason: str (optional) - Explanation (LLM only)
                
            Candidates are sorted by reranker_score (descending).
            Candidates below threshold are filtered out.
        """
        ...


def get_evaluator(config_path: str = "llm.yaml") -> CacheEvaluator:
    """
    Get the configured evaluator instance.
    
    Loads configuration from llm.yaml's evaluator section.
    Attempts primary evaluator, falls back to alternate on failure.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        CacheEvaluator: Configured evaluator instance
        
    Raises:
        RuntimeError: If both primary and fallback evaluators fail
    """
    from cache.config import load_evaluator_config, validate_evaluator_config
    
    # Load and validate configuration
    config = load_evaluator_config(config_path)
    config = validate_evaluator_config(config)
    
    primary_type = config.get("type", "cross_encoder")
    
    # Try primary evaluator
    try:
        if primary_type == "cross_encoder":
            return create_cross_encoder_evaluator(
                threshold=config["cross_encoder"]["threshold"],
                model=config["cross_encoder"]["model"]
            )
        elif primary_type == "llm":
            return create_llm_evaluator(
                threshold=config["llm"]["threshold"],
                batch_size=config["llm"]["batch_size"]
            )
        else:
            raise ValueError(f"Unknown evaluator type: {primary_type}")
    except Exception as e:
        logger.warning(f"Primary evaluator ({primary_type}) failed: {e}")
        
        # Try fallback evaluator
        fallback_type = "llm" if primary_type == "cross_encoder" else "cross_encoder"
        logger.info(f"Attempting fallback to {fallback_type} evaluator")
        
        try:
            if fallback_type == "cross_encoder":
                return create_cross_encoder_evaluator(
                    threshold=config["cross_encoder"]["threshold"],
                    model=config["cross_encoder"]["model"]
                )
            else:  # fallback_type == "llm"
                return create_llm_evaluator(
                    threshold=config["llm"]["threshold"],
                    batch_size=config["llm"]["batch_size"]
                )
        except Exception as fallback_error:
            logger.error(f"Fallback evaluator ({fallback_type}) also failed: {fallback_error}")
            raise RuntimeError(
                f"Both primary ({primary_type}) and fallback ({fallback_type}) evaluators failed. "
                f"Primary error: {e}. Fallback error: {fallback_error}"
            )


def create_cross_encoder_evaluator(threshold: float = 0.7, model: str = None) -> CacheEvaluator:
    """
    Create a CrossEncoder-based evaluator.
    
    Args:
        threshold: Minimum similarity score for cache hit (0.0-1.0)
        model: HuggingFace model name or path
        
    Returns:
        CacheEvaluator: CrossEncoder evaluator instance
    """
    from cache.cross_encoder import CrossEncoder, CrossEncoderReranker
    
    if model is None:
        model = "Alibaba-NLP/gte-reranker-modernbert-base"
    
    logger.info(f"Creating CrossEncoder evaluator with model={model}, threshold={threshold}")
    
    cross_encoder = CrossEncoder(model_name_or_path=model)
    reranker = CrossEncoderReranker(cross_encoder, threshold=threshold)
    
    return reranker


def create_llm_evaluator(threshold: float = 0.8, batch_size: int = 5) -> CacheEvaluator:
    """
    Create an LLM-based evaluator.
    
    Args:
        threshold: Minimum score for cache hit (0.0-1.0)
        batch_size: Batch size for LLM API calls
        
    Returns:
        CacheEvaluator: LLM evaluator instance
    """
    from cache.llm_evaluator import LLMEvaluator, LLMReranker
    
    logger.info(f"Creating LLM evaluator with threshold={threshold}, batch_size={batch_size}")
    
    # Use the configured evaluator model from llm.yaml
    llm_evaluator = LLMEvaluator.construct_with_gpt()
    reranker = LLMReranker(llm_evaluator, batch_size=batch_size, threshold=threshold)
    
    return reranker
