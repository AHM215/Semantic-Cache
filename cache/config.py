import getpass
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import yaml
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("llm-config")


config = dict(
    redis_url=os.getenv("REDIS_URL", "redis://localhost:6379"),
    cache_name=os.getenv("CACHE_NAME", "semantic-cache"),
    distance_threshold=float(os.getenv("CACHE_DISTANCE_THRESHOLD", "0.3")),
    ttl_seconds=int(os.getenv("CACHE_TTL_SECONDS", "3600")),
)


def load_llm_config(config_path: str = "llm.yaml") -> dict:
    """
    Load and validate LLM configuration from YAML file.
    
    Args:
        config_path: Path to the LLM configuration file (default: llm.yaml)
        
    Returns:
        dict: Loaded configuration with interpolated environment variables
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config is invalid or missing required sections
    """
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"LLM config not found: {config_path}")
    
    try:
        with open(path) as f:
            config = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML syntax in {config_path}: {e}")
    
    if not config:
        raise ValueError(f"Empty configuration file: {config_path}")
    
    # Validate required sections
    if "model_list" not in config or not config["model_list"]:
        raise ValueError("Missing or empty 'model_list' section in configuration")
    
    if "role_aliases" not in config or not config["role_aliases"]:
        raise ValueError("Missing or empty 'role_aliases' section in configuration")
    
    # Validate model names are unique
    model_names = [m.get("model_name") for m in config["model_list"]]
    if len(model_names) != len(set(model_names)):
        raise ValueError("Duplicate model names found in model_list")
    
    # Validate role aliases reference existing models
    for role, model_name in config["role_aliases"].items():
        if model_name not in model_names:
            raise ValueError(
                f"Role '{role}' references unknown model: {model_name}. "
                f"Available models: {', '.join(model_names)}"
            )
    
    # Interpolate environment variables in API keys
    for model in config.get("model_list", []):
        params = model.get("litellm_params", {})
        if "api_key" in params:
            key_ref = params["api_key"]
            if isinstance(key_ref, str) and key_ref.startswith("os.environ/"):
                env_var = key_ref.split("/", 1)[1]
                env_value = os.environ.get(env_var, "")
                if not env_value:
                    logger.warning(
                        f"Environment variable {env_var} not set for model {model.get('model_name')}"
                    )
                params["api_key"] = env_value
    
    logger.info(f"Loaded {len(config['model_list'])} models from {config_path}")
    logger.info(f"Role aliases: {', '.join(config['role_aliases'].keys())}")
    
    return config


def get_model_for_role(role: str, config_path: str = "llm.yaml"):
    """
    Get a configured LLM model instance for a specific role.
    
    Args:
        role: Role name (e.g., 'analysis_model', 'research_model', 'evaluator_model')
        config_path: Path to the LLM configuration file (default: llm.yaml)
        
    Returns:
        ChatLiteLLM: Configured model instance
        
    Raises:
        ValueError: If role not found or model configuration invalid
    """
    from langchain_litellm import ChatLiteLLM
    from langchain_ollama import ChatOllama
    
    try:
        config = load_llm_config(config_path)
        
        # Get model name for role
        model_name = config.get("role_aliases", {}).get(role)
        if not model_name:
            raise ValueError(
                f"No model configured for role: {role}. "
                f"Available roles: {', '.join(config.get('role_aliases', {}).keys())}"
            )
        
        # Find model configuration
        model_config = next(
            (m for m in config["model_list"] if m["model_name"] == model_name),
            None
        )
        if not model_config:
            raise ValueError(f"Model not found: {model_name}")
        
        params = model_config["litellm_params"]
        model_id = params["model"]

        if model_id.startswith("ollama/"):
            actual_model = model_id.replace("ollama/", "")
            logger.info(f"Initializing Native ChatOllama for {role}: {actual_model}")
            
            return ChatOllama(
                model=actual_model,
                base_url=params.get("api_base", "http://localhost:11434"),
                temperature=params.get("temperature", 0.2)
            )
        
        # Create ChatLiteLLM instance
        llm_kwargs = {
            "model": model_id,
        }
        
        if "api_base" in params:
            llm_kwargs["api_base"] = params["api_base"]
        
        if "api_key" in params and params["api_key"]:
            llm_kwargs["api_key"] = params["api_key"]
        
        logger.info(f"Initialized {role} with model: {params['model']}")
        return ChatLiteLLM(**llm_kwargs)
        
    except Exception as e:
        logger.error(f"Failed to load model for role '{role}': {e}")
        raise


def load_evaluator_config(config_path: str = "llm.yaml") -> dict:
    """
    Load evaluator configuration from llm.yaml.
    
    Args:
        config_path: Path to the LLM configuration file (default: llm.yaml)
        
    Returns:
        dict: Evaluator configuration with defaults applied
        
    Example return value:
        {
            "type": "cross_encoder",
            "cross_encoder": {
                "model": "Alibaba-NLP/gte-reranker-modernbert-base",
                "threshold": 0.7
            },
            "llm": {
                "threshold": 0.8,
                "batch_size": 5
            }
        }
    """
    config = load_llm_config(config_path)
    
    # Get evaluator section with defaults
    evaluator_config = config.get("evaluator", {})
    
    # Apply defaults
    result = {
        "type": evaluator_config.get("type", "cross_encoder"),
        "cross_encoder": {
            "model": evaluator_config.get("cross_encoder", {}).get(
                "model", "Alibaba-NLP/gte-reranker-modernbert-base"
            ),
            "threshold": evaluator_config.get("cross_encoder", {}).get("threshold", 0.7),
        },
        "llm": {
            "threshold": evaluator_config.get("llm", {}).get("threshold", 0.8),
            "batch_size": evaluator_config.get("llm", {}).get("batch_size", 5),
        },
    }
    
    logger.info(f"Loaded evaluator config: type={result['type']}")
    return result


def validate_evaluator_config(config: dict) -> dict:
    """
    Validate and normalize evaluator configuration.
    
    Args:
        config: Evaluator configuration dictionary
        
    Returns:
        dict: Validated and normalized configuration
        
    Raises:
        ValueError: If configuration is invalid
    """
    # Validate evaluator type
    evaluator_type = config.get("type", "cross_encoder")
    if evaluator_type not in ["cross_encoder", "llm"]:
        raise ValueError(
            f"Invalid evaluator type: {evaluator_type}. "
            "Must be 'cross_encoder' or 'llm'"
        )
    
    # Validate and clamp cross_encoder threshold
    ce_threshold = config.get("cross_encoder", {}).get("threshold", 0.7)
    if not isinstance(ce_threshold, (int, float)):
        logger.warning(f"Invalid cross_encoder threshold: {ce_threshold}, using default 0.7")
        ce_threshold = 0.7
    elif ce_threshold < 0.0 or ce_threshold > 1.0:
        logger.warning(f"cross_encoder threshold {ce_threshold} out of range [0.0, 1.0], clamping")
        ce_threshold = max(0.0, min(1.0, ce_threshold))
    
    # Validate and clamp llm threshold
    llm_threshold = config.get("llm", {}).get("threshold", 0.8)
    if not isinstance(llm_threshold, (int, float)):
        logger.warning(f"Invalid llm threshold: {llm_threshold}, using default 0.8")
        llm_threshold = 0.8
    elif llm_threshold < 0.0 or llm_threshold > 1.0:
        logger.warning(f"llm threshold {llm_threshold} out of range [0.0, 1.0], clamping")
        llm_threshold = max(0.0, min(1.0, llm_threshold))
    
    # Validate batch_size
    batch_size = config.get("llm", {}).get("batch_size", 5)
    if not isinstance(batch_size, int) or batch_size <= 0:
        logger.warning(f"Invalid batch_size: {batch_size}, using default 5")
        batch_size = 5
    
    # Return normalized config
    return {
        "type": evaluator_type,
        "cross_encoder": {
            "model": config.get("cross_encoder", {}).get(
                "model", "Alibaba-NLP/gte-reranker-modernbert-base"
            ),
            "threshold": float(ce_threshold),
        },
        "llm": {
            "threshold": float(llm_threshold),
            "batch_size": int(batch_size),
        },
    }