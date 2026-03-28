import logging
import os
# from dataclasses import dataclass
from pathlib import Path
# from typing import Optional

import yaml
# from dotenv import load_dotenv

# load_dotenv()

logger = logging.getLogger("llm-config")
_analysis_llm = None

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

def get_analysis_llm():
    """Get the configured analysis LLM instance."""
    global _analysis_llm
    if _analysis_llm is None:
        try:
            _analysis_llm = get_model_for_role("analysis_model")
            # Apply default parameters for analysis role
            _analysis_llm.temperature = 0.1
            # _analysis_llm.max_tokens = 400
            # _analysis_llm.num_predict = 400
        except Exception as e:
            logger.error(f"Failed to initialize analysis LLM: {e}")
            raise RuntimeError(
                "Could not load analysis model from configuration. "
                "Please check llm.yaml and ensure analysis_model is configured."
            ) from e
    return _analysis_llm


from langchain.schema import HumanMessage, SystemMessage
query = """
I'm evaluating your platform for our enterprise needs. We need to understand your 
security and compliance standards including SOC2 status, want to know the API rate 
limits for the Pro plan since we're considering that tier, need details about 
Salesforce integration capabilities, and want to understand your payment options 
including whether you support ACH transfers.
"""
decomposition_prompt = f"""
    Analyze this customer support query and determine if it needs to be broken down into sub-questions.
    
    Original query: {query}
    
    Rules:
    - If the query has multiple distinct aspects that would benefit from separate research, break it into 2-4 specific sub-questions
    - Each sub-question should be self-contained and cacheable
    
    If breaking down, provide ONLY the sub-questions, one per line, no numbering.
    """


response = get_analysis_llm().invoke(
    [HumanMessage(content=decomposition_prompt)]
)
print(f"Response from decomposition LLM: {response}")

print(f"Response from decomposition LLM: {response.content}")
