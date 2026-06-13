import logging
from hashlib import new
from typing import List, Optional
from abc import ABC, abstractmethod
import numpy as np
from openai import OpenAI
from app.core.config import settings
from google import genai
from google.genai import types
# from langchain.embeddings.base import Embeddings
# from langchain.embeddings.openai import OpenAIEmbeddings
# from langchain.embeddings.huggingface import HuggingFaceEmbeddings

logger = logging.getLogger(__name__)

class EmbeddingService(ABC):
    """Abstract base class for embedding services."""

    @abstractmethod
    def embed_text(self, text: str) -> List[float]:
        """Embed a single text string."""
        pass

    @abstractmethod
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Embed multiple text strings."""
        pass

    @abstractmethod
    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embeddings."""
        pass
    
    def embed_documents(self, texts: list[str]):

        response = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=texts
        )
        return [x.embedding for x in response.data]
    
    
    def embed_query(self, text: str):

        response = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )

        return response.data[0].embedding


class OpenAIEmbeddingService(EmbeddingService):
    """Embedding service using OpenAI API."""

    def __init__(self, api_key: str, model: str = "text-embedding-3-small"):
        """
        Initialize OpenAI embedding service.
        
        Args:
            api_key: OpenAI API key
            model: Model name for embeddings
        """
        self.client = OpenAI(api_key=api_key);
        self.model = model
        self._dimension = None

    def embed_text(self, text: str) -> List[float]:
        """Embed a single text string."""
        try:
            embedding = self.embed_query(text)
            return embedding
        except Exception as e:
            logger.error(f"Error embedding text: {str(e)}")
            raise

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Embed multiple text strings."""
        try:
            embeddings = self.embed_documents(texts)
            return embeddings
        except Exception as e:
            logger.error(f"Error embedding texts: {str(e)}")
            raise

    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embeddings."""
        if self._dimension is None:
            sample_embedding = self.embed_text("test")
            self._dimension = len(sample_embedding)
        return self._dimension
    

class HuggingFaceEmbeddingService(EmbeddingService):
    """Embedding service using Hugging Face models."""

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize Hugging Face embedding service.
        
        Args:
            model_name: Model name from Hugging Face
        """
        self.embeddings = HuggingFaceEmbeddings(model_name=model_name)
        self.model_name = model_name
        self._dimension = None

    def embed_text(self, text: str) -> List[float]:
        """Embed a single text string."""
        try:
            embedding = self.embeddings.embed_query(text)
            return embedding
        except Exception as e:
            logger.error(f"Error embedding text: {str(e)}")
            raise

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Embed multiple text strings."""
        try:
            embeddings = self.embeddings.embed_documents(texts)
            return embeddings
        except Exception as e:
            logger.error(f"Error embedding texts: {str(e)}")
            raise

    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embeddings."""
        if self._dimension is None:
            sample_embedding = self.embed_text("test")
            self._dimension = len(sample_embedding)
        return self._dimension


class EmbeddingServiceFactory:
    """Factory for creating embedding service instances."""

    _services = {
        "openai": OpenAIEmbeddingService,
        "huggingface": HuggingFaceEmbeddingService,
    }

    @classmethod
    def create(cls, service_type: str, **kwargs) -> EmbeddingService:
        """
        Create an embedding service instance.
        
        Args:
            service_type: Type of embedding service ("openai" or "huggingface")
            **kwargs: Additional arguments for the service
            
        Returns:
            EmbeddingService instance
        """
        if service_type not in cls._services:
            raise ValueError(f"Unknown service type: {service_type}")
        
        service_class = cls._services[service_type]
        logger.info(f"Creating {service_type} embedding service")
        return service_class(**kwargs)


class GoogleGeminiEmbeddingService(EmbeddingService):
    """Embedding service using Google Gemini embeddings."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-embed-1"):
        # try:
        #     import google as genai
            
        # except ImportError:
        #     raise RuntimeError("google library is required for GoogleGeminiEmbeddingService")

        self.genai = genai
        self.api_key = api_key or getattr(settings, "GEMINI_API_KEY", None)
        if not self.api_key:
            raise ValueError("Google API key is required for GoogleGeminiEmbeddingService")
        # configure the client
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model = "gemini-embedding-001"
        self._dimension = None

    def embed_text(self, text: str) -> List[float]:
        try:
            resp =self.client.models.embed_content(model=self.model, contents=text)
            # return resp["embedding"] if isinstance(resp, dict) and "embedding" in resp else resp[0]["embedding"]
           # If you only passed a single string to contents
            if isinstance(resp, list): return [item.values for item in resp.embeddings] 
            else: return resp.embeddings[0].values
        except Exception as e:
            logger.error(f"Error embedding text with Gemini: {e}")
            raise

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        try:
            resp = self.client.models.embed_content(model=self.model, contents=texts)
            print("Input chunks:", len(texts))
            print("Response type:", type(resp))
            print("Has embeddings:", hasattr(resp, "embeddings"))
            # Extract embeddings from response
            if hasattr(resp, 'embeddings'):
                return [item.values for item in resp.embeddings]
            elif isinstance(resp, dict) and "data" in resp:
                return [d.get("embedding") for d in resp["data"]]
            else:
                return resp
        except Exception as e:
            logger.error(f"Error embedding texts with Gemini: {e}")
            raise

    def get_embedding_dimension(self) -> int:
        if self._dimension is None:
            sample = self.embed_text("test")
            self._dimension = len(sample)
        return self._dimension

    def generate_content(self, query: str, context: str) -> str:
        try:
            prompt = f"Context: {context}\n\nQuestion: {query}\n\nAnswer:"
            response = self.client.models.generate_content(
                model="gemini-2.5-flash-lite",
                contents=prompt,
                 config=types.GenerateContentConfig(max_output_tokens=500,temperature=0.1)
                # max_tokens=500
            )
            return response.text
        except Exception as e:
            logger.error(f"Error generating content with Gemini: {e}")
            raise
        