# app/utils/config.py
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(override=True)

class Config:
    # Gemini
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "models/gemini-2.0-flash")
    
    # Server
    MAX_TURNS = int(os.getenv("MAX_TURNS", "8"))
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # RAG
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    
    # Catalog
    ASSESSMENTS_DATA_PATH = os.getenv("ASSESSMENTS_DATA_PATH", "app/catalog/data/assessments.json")
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        gemini_key = cls.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY")
        if not gemini_key:
            print("WARNING: GEMINI_API_KEY not set")
            print("Get your API key from: https://makersuite.google.com/app/apikey")
        else:
            print(f"GEMINI_API_KEY found")
            print(f"Key starts with: {gemini_key[:10]}...")
            print(f"Using model: {cls.GEMINI_MODEL}")
            print(f"Using catalog: {cls.ASSESSMENTS_DATA_PATH}")

# Validate on import
Config.validate()