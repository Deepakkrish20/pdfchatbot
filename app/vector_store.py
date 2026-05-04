"""Vector store module for managing FAISS database."""

import logging
from pathlib import Path
from typing import List, Optional

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from app.embeddings import EmbeddingsManager

logger = logging.getLogger(__name__)


class VectorStoreManager:
    """Manager for FAISS vector store operations."""

    def __init__(
        self,
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        store_path: Optional[str | Path] = None,
    ):
        """
        Initialize Vector Store Manager.

        Args:
            embedding_model: Name of the embedding model to use
            store_path: Path to save/load the vector store
        """
        self.embeddings_manager = EmbeddingsManager(model_name=embedding_model)
        self.store_path = Path(store_path) if store_path else None
        self.vector_store: Optional[FAISS] = None

    def create_vector_store(self, text_chunks: List[str]) -> FAISS:
        """
        Create a new FAISS vector store from text chunks.

        Args:
            text_chunks: List of text chunks to embed and store

        Returns:
            FAISS vector store object

        Raises:
            ValueError: If text_chunks is empty
        """
        if not text_chunks:
            raise ValueError("text_chunks cannot be empty")

        try:
            logger.info(f"Creating vector store with {len(text_chunks)} chunks")

            documents = [
                Document(page_content=chunk, metadata={"chunk_index": idx})
                for idx, chunk in enumerate(text_chunks)
            ]

            self.vector_store = FAISS.from_documents(
                documents, self.embeddings_manager.embeddings
            )

            logger.info("Vector store created successfully")

            if self.store_path:
                self.save_vector_store()

            return self.vector_store

        except Exception as e:
            logger.error(f"Error creating vector store: {e}")
            raise

    def save_vector_store(self) -> None:
        """
        Save the current vector store to disk.

        Raises:
            ValueError: If vector store is not initialized
        """
        if self.vector_store is None:
            raise ValueError("Vector store is not initialized")

        if self.store_path is None:
            raise ValueError("Store path not set")

        try:
            logger.info(f"Saving vector store to {self.store_path}")
            self.vector_store.save_local(str(self.store_path))
            logger.info("Vector store saved successfully")
        except Exception as e:
            logger.error(f"Error saving vector store: {e}")
            raise

    def load_vector_store(self) -> FAISS:
        """
        Load FAISS vector store from disk.

        Returns:
            Loaded FAISS vector store

        Raises:
            FileNotFoundError: If store path does not exist
        """
        if self.store_path is None:
            raise ValueError("Store path not set")

        if not self.store_path.exists():
            raise FileNotFoundError(f"Vector store not found at {self.store_path}")

        try:
            logger.info(f"Loading vector store from {self.store_path}")
            self.vector_store = FAISS.load_local(
                str(self.store_path), self.embeddings_manager.embeddings
            )
            logger.info("Vector store loaded successfully")
            return self.vector_store
        except Exception as e:
            logger.error(f"Error loading vector store: {e}")
            raise

    def similarity_search(
        self, query: str, k: int = 5
    ) -> List[tuple[str, float]]:
        """
        Search for similar documents in the vector store.

        Args:
            query: Query string to search for
            k: Number of top results to return

        Returns:
            List of (document_content, similarity_score) tuples

        Raises:
            ValueError: If query is empty or vector store not initialized
        """
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")

        if self.vector_store is None:
            raise ValueError("Vector store is not initialized")

        try:
            logger.info(f"Searching for similar documents (k={k})")
            results = self.vector_store.similarity_search_with_score(query, k=k)

            # FAISS returns distance scores (lower is better), convert to results
            search_results = [(doc.page_content, score) for doc, score in results]

            logger.info(f"Found {len(search_results)} documents (raw scores: {[s for _, s in search_results[:3]]})")
            return search_results

        except Exception as e:
            logger.error(f"Error performing similarity search: {e}")
            raise
