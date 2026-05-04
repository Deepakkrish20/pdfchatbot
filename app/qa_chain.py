"""QA Chain module for Retrieval-Augmented Generation (RAG)."""

import logging
from typing import Optional

from app.vector_store import VectorStoreManager

logger = logging.getLogger(__name__)


class RAGChain:
    """Retrieval-Augmented Generation chain for PDF Q&A."""

    def __init__(
        self,
        vector_store_manager: VectorStoreManager,
        llm_model: str = "HuggingFaceH4/zephyr-7b-beta",
    ):
        """
        Initialize RAG chain.

        Args:
            vector_store_manager: Initialized vector store manager
            llm_model: Name of the LLM model to use
        """
        self.vector_store_manager = vector_store_manager
        self.llm_model_name = llm_model
        logger.info(f"RAG Chain initialized with model: {llm_model}")

    def query(self, question: str) -> dict:
        """
        Ask a question about the PDF content using retrieval-augmented generation.

        Args:
            question: The question to ask

        Returns:
            Dictionary containing:
                - answer: The generated answer
                - source_documents: List of relevant document chunks
                - found: Boolean indicating if answer was found

        Raises:
            ValueError: If question is empty or vector store not initialized
        """
        if not question or not question.strip():
            raise ValueError("Question cannot be empty")

        try:
            logger.info(f"Processing question: {question}")

            # Retrieve relevant documents from vector store (strict k=3)
            retrieved_docs = self.vector_store_manager.similarity_search(question, k=3)

            if not retrieved_docs:
                logger.warning("No documents retrieved")
                return {
                    "answer": "Answer not found in document",
                    "source_documents": [],
                    "found": False,
                }

            # FAISS returns distance scores (lower = more similar)
            # Use documents without strict threshold since top-k results are already ranked best
            source_documents = [doc[0] for doc in retrieved_docs]
            context = "\n\n".join(source_documents)

            logger.info(f"Retrieved {len(source_documents)} chunks with scores: {[doc[1] for doc in retrieved_docs]}")

            # Generate a strict RAG answer based only on context
            answer = self._generate_answer(question, context, source_documents)

            logger.info(f"Answer generated successfully")

            return {
                "answer": answer,
                "source_documents": source_documents,
                "found": True,
            }

        except Exception as e:
            logger.error(f"Error processing question: {e}")
            return {
                "answer": "Error processing question",
                "source_documents": [],
                "found": False,
            }

    def _generate_answer(self, question: str, context: str, source_docs: list) -> str:
        """
        Generate an answer based on retrieved context using strict RAG.

        Args:
            question: The original question
            context: Combined context from retrieved documents
            source_docs: List of source documents

        Returns:
            Generated answer text (ONLY from context)
        """
        try:
            # Try to use HuggingFace Hub for generation
            from langchain_community.llms import HuggingFaceHub

            try:
                llm = HuggingFaceHub(
                    repo_id=self.llm_model_name,
                    model_kwargs={"temperature": 0.1, "max_length": 256},
                    huggingfacehub_api_token=None,
                )

                # STRICT RAG PROMPT - enforces document-only answers
                prompt = f"""You are a helpful assistant that answers ONLY from the given context.
If the answer is not in the context, respond with exactly: "Answer not found in document"
Do not use external knowledge or make assumptions.
Answer the question based ONLY on the following context.

CONTEXT:
{context[:1500]}

QUESTION:
{question}

ANSWER:"""

                logger.info("Generating answer using LLM (strict RAG mode)")
                response = llm(prompt).strip()
                
                # Validate response
                if not response or len(response) < 5:
                    return self._create_summary_answer(question, source_docs)
                
                return response

            except Exception as llm_error:
                logger.warning(
                    f"LLM generation failed ({llm_error}), using summary fallback"
                )
                return self._create_summary_answer(question, source_docs)

        except ImportError:
            logger.info("HuggingFace Hub not available, using summary fallback")
            return self._create_summary_answer(question, source_docs)

    def _create_summary_answer(self, question: str, source_docs: list) -> str:
        """
        Create a basic answer by extracting relevant content from documents.

        Args:
            question: The original question
            source_docs: List of source documents

        Returns:
            Summary-based answer (still document-grounded)
        """
        if not source_docs:
            return "Answer not found in document"

        # Combine source documents
        combined = " ".join(source_docs)

        if not combined.strip():
            return "Answer not found in document"

        # Clean up and prepare text
        combined = combined.replace("\n\n", ". ").replace("\n", " ")
        
        # Split into sentences properly
        import re
        sentences = re.split(r'[.!?\n]+', combined)
        sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 15]

        if not sentences:
            # If no proper sentences, return first part of combined text
            return combined[:500] + "..." if len(combined) > 500 else combined

        # Try to find sentences matching question keywords
        lower_question = question.lower()
        question_words = set(word for word in lower_question.split() if len(word) > 3)
        
        # Score sentences by keyword matches
        sentence_scores = []
        for i, sentence in enumerate(sentences[:10]):  # Check first 10 sentences
            lower_sentence = sentence.lower()
            score = sum(1 for word in question_words if word in lower_sentence)
            if score > 0:
                sentence_scores.append((i, sentence, score))
        
        # If we found matching sentences, use them
        if sentence_scores:
            sentence_scores.sort(key=lambda x: -x[2])  # Sort by score descending
            # Take top 3 matching sentences, then sort by original order
            top_sentences = sorted(sentence_scores[:3], key=lambda x: x[0])
            answer = ". ".join([s[1] for s in top_sentences])
            return answer + "." if not answer.endswith(".") else answer
        
        # If no matches found, return first 2-3 sentences
        answer = ". ".join(sentences[:2])
        return answer + "." if not answer.endswith(".") else answer


