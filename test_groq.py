import os
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from src.utils.model_loader import model_loader
from config.settings import settings

def test_groq_loading():
    print("Testing Groq loading...")
    
    # Mock API key if not set for testing loading logic
    if not settings.GROQ_API_KEY:
        print("GROQ_API_KEY not set, setting a dummy key for loading test...")
        os.environ["GROQ_API_KEY"] = "gsk_dummy_key"
        # Re-initialize settings and model_loader or manually inject
        settings.GROQ_API_KEY = "gsk_dummy_key"
        model_loader._initialize_models()
    
    available_models = model_loader.list_available_models()
    print(f"Available models: {available_models}")
    
    if "groq" in available_models:
        print("✓ Groq model successfully registered in model_loader")
        groq_model = model_loader.get_model("groq")
        print(f"Groq model instance: {type(groq_model)}")
    else:
        print("✗ Groq model NOT found in model_loader")

if __name__ == "__main__":
    test_groq_loading()
