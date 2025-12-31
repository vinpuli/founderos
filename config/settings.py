# config/settings.py
"""
Configuration settings for the BMC pipeline
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Main configuration class"""
    
    # Project paths 
    BASE_DIR = Path(__file__).parent.parent
    MODELS_DIR = BASE_DIR / "models"
    LOGS_DIR = BASE_DIR / "logs"
    OUTPUT_DIR = BASE_DIR / "output"
    STAGES_OUTPUT_DIR = OUTPUT_DIR / "stages"
    
    # API Keys
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    ZEN_AI_API_KEY = os.getenv("ZEN_AI_API_KEY", "")
    NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
    
    # Model configurations
    CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")
    GROQ_DEFAULT_MODEL = os.getenv("GROQ_DEFAULT_MODEL", "openai/gpt-oss-20b")
    ZEN_AI_DEFAULT_MODEL = os.getenv("ZEN_AI_DEFAULT_MODEL", "glm-4")
    ZEN_AI_BASE_URL = os.getenv("ZEN_AI_BASE_URL", "https://api.z.ai/api/paas/v4/")
    NVIDIA_DEFAULT_MODEL = os.getenv("NVIDIA_DEFAULT_MODEL", "openai/gpt-oss-20b")
    NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "300"))
    
    # Database settings
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB = int(os.getenv("REDIS_DB", "0"))
    
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
    POSTGRES_DB = os.getenv("POSTGRES_DB", "bmc_pipeline")
    POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "")
    
    # Vector database
    CHROMA_PERSIST_DIRECTORY = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
    
    # Pipeline settings
    MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "3"))
    ENABLE_CACHING = os.getenv("ENABLE_CACHING", "true").lower() == "true"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # Stage output settings
    SAVE_STAGES_OUTPUT = os.getenv("SAVE_STAGES_OUTPUT", "true").lower() == "true"
    STAGES_OUTPUT_FORMAT = os.getenv("STAGES_OUTPUT_FORMAT", "md,yaml").split(",")
    
    # Model paths
    LLAMA3_MODEL = os.getenv("LLAMA3_MODEL_PATH", "llama3:8b")
    MISTRAL_MODEL = os.getenv("MISTRAL_MODEL_PATH", "mistral:7b")
    PHI3_MODEL = os.getenv("PHI3_MODEL_PATH", "phi3:mini")
    
    # Agent-to-Model mapping (Provider)
    AGENT_MODEL_MAPPING = {
        "orchestrator": "nvidia",
        "empathy_research": "nvidia",
        "market_intelligence": "nvidia",
        "ideation": "nvidia",
        "idea_analyzer": "nvidia",
        "strategy_planning": "nvidia",
        "validation": "nvidia",
        "bmc": "nvidia",
        "simulation": "nvidia",
        "financial": "deterministic",
        "learning": "deterministic"
    }
    
    # Agent-to-Groq-Model mapping (Specific model name)
    AGENT_GROQ_MODEL_MAPPING = {
        "orchestrator": "llama3-8b-8192",
        "empathy_research": "llama3-8b-8192",
        "market_intelligence": "llama3-8b-8192",
        "ideation": "llama3-8b-8192",
        "idea_analyzer": "llama3-8b-8192",
        "strategy_planning": "llama3-8b-8192",
        "validation": "llama-3.3-70b-versatile",
        "bmc": "llama3-8b-8192",
        "simulation": "llama3-8b-8192"
    }
    
    @classmethod
    def get_model_for_agent(cls, agent_name: str) -> dict:
        """Get the model configuration for a specific agent"""
        provider = cls.AGENT_MODEL_MAPPING.get(agent_name, "groq")
        
        if provider == "deterministic":
            return {"provider": "deterministic", "model": None}
        
        model_name = None
        if provider == "groq":
            model_name = cls.AGENT_GROQ_MODEL_MAPPING.get(agent_name, cls.GROQ_DEFAULT_MODEL)
        elif provider == "zen_ai":
            model_name = cls.ZEN_AI_DEFAULT_MODEL
        elif provider == "nvidia":
            model_name = cls.NVIDIA_DEFAULT_MODEL
        elif provider == "claude":
            model_name = cls.CLAUDE_MODEL
        elif provider == "llama3":
            model_name = cls.LLAMA3_MODEL
        elif provider == "mistral":
            model_name = cls.MISTRAL_MODEL
        elif provider == "phi3":
            model_name = cls.PHI3_MODEL
            
        return {"provider": provider, "model": model_name}
    
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories"""
        for directory in [cls.MODELS_DIR, cls.LOGS_DIR, cls.OUTPUT_DIR, cls.STAGES_OUTPUT_DIR]:
            directory.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()