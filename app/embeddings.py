"""Embeddings module for converting text to vector representations."""

import logging
from typing import List

from langchain_community.embeddings import HuggingFaceEmbeddings

logger = logging.getLogger(__name__)


class EmbeddingsManager:
    """Manager for creating and handling embeddings."""

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize embeddings manager with a Hugging Face model.

        Args:
            model_name: Name of the Hugging Face embedding model to use
        """
        try:
            logger.info(f"Loading embedding model: {model_name}")
            self.embeddings = HuggingFaceEmbeddings(model_name=model_name)
            logger.info("Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading embedding model: {e}")
            raise

    def create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Create embeddings for a list of texts.

        Args:
            texts: List of text strings to embed

        Returns:
            List of embedding vectors

        Raises:
            ValueError: If texts list is empty
        """
        if not texts:
            raise ValueError("texts list cannot be empty")

        try:
            logger.info(f"Creating embeddings for {len(texts)} text chunks")
            embeddings = self.embeddings.embed_documents(texts)
            logger.info(f"Successfully created {len(embeddings)} embeddings")
            return embeddings
        except Exception as e:
            logger.error(f"Error creating embeddings: {e}")
            raise

    def embed_query(self, query: str) -> List[float]:
        """
        Create an embedding for a single query string.

        Args:
            query: Query string to embed

        Returns:
            Embedding vector for the query

        Raises:
            ValueError: If query is empty
        """
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")

        try:
            logger.info("Creating embedding for query")
            embedding = self.embeddings.embed_query(query)
            return embedding
        except Exception as e:
            logger.error(f"Error embedding query: {e}")
            raise
