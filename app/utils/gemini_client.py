# app/utils/gemini_client.py
import google.generativeai as genai
from app.utils.config import Config
from app.utils.logger import logger
import time

class GeminiClient:
    _model = None
    _current_model = None
    
    @classmethod
    def get_model(cls):
        if cls._model is None:
            if not Config.GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY not set")
            
            genai.configure(api_key=Config.GEMINI_API_KEY)
            
            # Models to try in order
            models_to_try = [
                Config.GEMINI_MODEL,
                "models/gemini-2.0-flash",
                "models/gemini-2.0-flash-lite",
                "models/gemini-2.5-flash",
                "models/gemini-1.5-flash"
            ]
            
            selected_model = None
            for model_name in models_to_try:
                try:
                    test_model = genai.GenerativeModel(model_name)
                    test_model.generate_content("test")
                    selected_model = model_name
                    logger.info(f"Successfully initialized model: {model_name}")
                    break
                except Exception as e:
                    logger.debug(f"Model {model_name} not available: {e}")
                    continue
            
            if selected_model is None:
                selected_model = "models/gemini-2.0-flash"
                logger.warning(f"No model found, using fallback: {selected_model}")
            
            cls._current_model = selected_model
            cls._model = genai.GenerativeModel(selected_model)
            logger.info(f"Gemini client initialized with model: {selected_model}")
        
        return cls._model
    
    @classmethod
    def generate_response(cls, messages: list, retry_count: int = 3) -> str:
        model = cls.get_model()
        
        for attempt in range(retry_count):
            try:
                # Convert messages to Gemini format
                formatted_messages = []
                for msg in messages:
                    if isinstance(msg, dict):
                        role = msg.get("role", "user")
                        content = msg.get("content", "")
                        if role == "system":
                            formatted_messages.append(f"System instruction: {content}")
                        elif role == "assistant":
                            formatted_messages.append(f"Assistant: {content}")
                        else:
                            formatted_messages.append(f"User: {content}")
                
                prompt = "\n\n".join(formatted_messages)
                
                if "System instruction" in prompt:
                    prompt = prompt + "\n\nProvide a helpful, conversational response."
                
                response = model.generate_content(prompt)
                return response.text.strip()
                
            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg or "quota" in error_msg.lower():
                    wait_time = (attempt + 1) * 5  # 5, 10, 15 seconds
                    logger.warning(f"Quota exceeded. Waiting {wait_time} seconds... (Attempt {attempt + 1}/{retry_count})")
                    time.sleep(wait_time)
                    continue
                else:
                    logger.error(f"Gemini API error: {str(e)}")
                    raise
        
        raise Exception(f"Failed after {retry_count} attempts. Quota exceeded or API error.")