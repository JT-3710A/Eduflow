"""
LM STUDIO MODEL - lm_studio_model.py
=====================================
PURPOSE: Single LLM connection for entire EduFlow system
USED BY: chat_service.py, quiz_service.py, gap_service.py
SERVER:  LM Studio @ http://192.168.1.88:1234/v1
MODEL:   llama-2-7b-chat

METHODS:
- __init__()        → Connect to LM Studio
- invoke()          → Send prompt, get text response
- invoke_json()     → Send prompt, get JSON response
- test_connection() → Check if LM Studio is running
"""

from langchain_openai import ChatOpenAI


class LMStudioModel:
    """Single LLM wrapper for EduFlow"""
    
    def __init__(self,
                 base_url: str = "http://192.168.1.88:1234/v1",
                 api_key: str = "test-api",
                 model_name: str = "llama-2-7b-chat",
                 temperature: float = 0.3):
        """Initialize LM Studio connection"""
        self.base_url = base_url
        self.api_key = api_key
        self.model_name = model_name
        self.temperature = temperature

        # Initialize LLM connection
        self.llm = ChatOpenAI(
            base_url=base_url,
            api_key=api_key,
            model=model_name,
            temperature=temperature,
        )
        print(f"[OK] LM Studio Model initialized")
        print(f"  URL:   {base_url}")
        print(f"  Model: {model_name}")

    def invoke(self, prompt: str) -> str:
        """Send prompt to LLM and get text response"""
        try:
            response = self.llm.invoke(prompt)
            return response.content if hasattr(response, 'content') else str(response)
        except Exception as e:
            return f"Error invoking LLM: {str(e)}"

    def invoke_json(self, prompt: str) -> str:
        """Send prompt to LLM and get JSON response"""
        try:
            json_prompt = f"""{prompt}\n\nIMPORTANT: Return ONLY valid JSON. No markdown, no extra text."""
            response = self.llm.invoke(json_prompt)
            return response.content if hasattr(response, 'content') else str(response)
        except Exception as e:
            return f"Error invoking LLM: {str(e)}"

    def test_connection(self) -> dict:
        """Test if LM Studio server is running"""
        try:
            response = self.llm.invoke("Say OK")
            return {
                "success": True,
                "status": "LM Studio is running",
                "model": self.model_name,
                "url": self.base_url,
            }
        except Exception as e:
            return {
                "success": False,
                "status": "LM Studio is NOT running",
                "error": str(e),
                "url": self.base_url,
            }

    def get_model_info(self) -> dict:
        """Get information about current LLM"""
        return {
            "model_name": self.model_name,
            "base_url": self.base_url,
            "temperature": self.temperature,
        }