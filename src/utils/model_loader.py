# ============================================================================
# FILE: src/utils/model_loader.py
# ============================================================================

from typing import Dict, Optional, Union, Any
from langchain_anthropic import ChatAnthropic
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_community.llms import Ollama
from langchain_core.language_models.llms import BaseLLM as LLM
from config.settings import settings
import logging

logger = logging.getLogger(__name__)

class ModelLoader:
    """Manages loading and caching of different LLM models"""
    
    def __init__(self):
        # Cache models by provider:model_name
        self._models: Dict[str, Any] = {}
        # Avoid eager initialization to prevent import blocks
        # self._initialize_models()
    
    def _initialize_models(self):
        """Initialize default models"""
        logger.info("Initializing default models...")
        
        # We don't pre-initialize everything anymore, 
        # but we can pre-load the defaults if keys are present
        if settings.ANTHROPIC_API_KEY:
            self.get_model("claude", settings.CLAUDE_MODEL)
            
        if settings.GROQ_API_KEY:
            self.get_model("groq", settings.GROQ_DEFAULT_MODEL)
            
        if settings.ZEN_AI_API_KEY:
            self.get_model("zen_ai", settings.ZEN_AI_DEFAULT_MODEL)
            
        if (hasattr(settings, "NVIDIA_API_KEY") 
            and settings.NVIDIA_API_KEY):
            self.get_model("nvidia", settings.NVIDIA_DEFAULT_MODEL)
            
        # Pre-load Ollama defaults
        try:
            self.get_model("llama3", settings.LLAMA3_MODEL)
            self.get_model("mistral", settings.MISTRAL_MODEL)
            self.get_model("phi3", settings.PHI3_MODEL)
        except Exception as e:
            logger.warning(f"Failed to initialize default Ollama models: {e}")
    
    def get_model(self, provider: str, model_name: str) -> Optional[Any]:
        """Get or create a model instance"""
        cache_key = f"{provider}:{model_name}"
        
        if cache_key in self._models:
            return self._models[cache_key]
        
        try:
            model = None
            if provider == "claude":
                if not settings.ANTHROPIC_API_KEY: 
                    raise ValueError("ANTHROPIC_API_KEY not set")
                model = ChatAnthropic(
                    model=model_name,
                    anthropic_api_key=settings.ANTHROPIC_API_KEY,
                    temperature=0.7,
                    max_tokens=8192
                )
            elif provider == "groq":
                if not settings.GROQ_API_KEY:
                    raise ValueError("GROQ_API_KEY not set")
                model = ChatGroq(
                    model=model_name,
                    groq_api_key=settings.GROQ_API_KEY,
                    temperature=0.7,
                    max_tokens=8192
                )
            elif provider == "zen_ai":
                if not settings.ZEN_AI_API_KEY:
                    raise ValueError("ZEN_AI_API_KEY not set")
                model = ChatOpenAI(
                    model=model_name,
                    api_key=settings.ZEN_AI_API_KEY,
                    base_url=settings.ZEN_AI_BASE_URL,
                    temperature=0.7,
                    max_tokens=8192
                )
            elif provider == "nvidia":
                if not hasattr(settings, "NVIDIA_API_KEY") or not settings.NVIDIA_API_KEY:
                    raise ValueError("NVIDIA_API_KEY not set")
                model = ChatNVIDIA(
                    model=model_name,
                    api_key=settings.NVIDIA_API_KEY,
                    base_url=settings.NVIDIA_BASE_URL,
                    temperature=0.7,
                    max_tokens=8192
                )
            elif provider in ["llama3", "mistral", "phi3", "ollama"]:
                model = Ollama(
                    model=model_name,
                    base_url=settings.OLLAMA_BASE_URL,
                    temperature=0.7,
                    timeout=settings.OLLAMA_TIMEOUT
                )
            
            if model:
                self._models[cache_key] = model
                logger.info(f"SUCCESS: {provider} model ({model_name}) initialized")
                return model
                
        except Exception as e:
            logger.error(f"Failed to initialize {provider} model ({model_name}): {e}")
            
        return None
    
    def get_model_for_agent(self, agent_name: str) -> Optional[Any]:
        """Get the appropriate model for an agent based on settings"""
        config = settings.get_model_for_agent(agent_name)
        
        provider = config["provider"]
        model_name = config["model"]
        
        if provider == "deterministic":
            return None
            
        return self.get_model(provider, model_name)
    
    def list_available_models(self) -> list:
        """List all cached models"""
        return list(self._models.keys())
    
    def test_model(self, provider: str, model_name: str) -> bool:
        """Test if a model is working"""
        model = self.get_model(provider, model_name)
        if model is None:
            return False
        
        try:
            response = model.invoke("Say 'test successful'")
            logger.info(f"Model {provider}:{model_name} test: {str(response)[:50]}...")
            return True
        except Exception as e:
            logger.error(f"Model {provider}:{model_name} test failed: {e}")
            return False


# Global model loader instance
model_loader = ModelLoader()