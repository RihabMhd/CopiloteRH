import logging
from abc import ABC, abstractmethod
from langchain_groq import ChatGroq
from app.config import settings

logger = logging.getLogger(__name__)

class LLMUnavailable(Exception):
    pass

class LLM(ABC):                                 
    @abstractmethod
    def generate(self, system: str, user: str) -> str: ...

class GroqLLM(LLM):
    def generate(self, system, user):
        if not settings.groq_api_key:
            logger.error("Groq key is missing")
            raise LLMUnavailable()
        try:
            chat = ChatGroq(model=settings.groq_model, temperature=0, api_key=settings.groq_api_key,
                            timeout=settings.groq_timeout_seconds, max_retries=1)
            return chat.invoke([("system", system), ("human", user)]).content
        except Exception as e:
            logger.error("Groq failed: %s", type(e).__name__)  
            raise LLMUnavailable() from e

def get_llm() -> LLM:
    return GroqLLM()