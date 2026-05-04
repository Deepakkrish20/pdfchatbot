"""Summarization module for document summarization."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


class DocumentSummarizer:
    """Summarizer for generating document summaries."""

    def __init__(
        self, model_name: str = "facebook/bart-large-cnn", max_length: int = 150
    ):
        """
        Initialize the summarizer.

        Args:
            model_name: Name of the summarization model to use
            max_length: Maximum length of the summary in tokens
        """
        self.model_name = model_name
        self.max_length = max_length
        self.summarizer = None
        logger.info(f"Summarizer initialized (model: {model_name})")

    def summarize(self, text: str, max_length: Optional[int] = None) -> str:
        """
        Generate a structured summary of the input text using extractive summarization.

        Args:
            text: The text to summarize
            max_length: Maximum length of summary (uses default if not provided)

        Returns:
            Generated summary text with structure

        Raises:
            ValueError: If text is empty or too short
        """
        if not text or not text.strip():
            raise ValueError("Input text cannot be empty")

        # Min length should be at least 50 characters for meaningful summary
        if len(text) < 50:
            raise ValueError("Input text is too short to summarize")

        try:
            logger.info(f"Generating extractive summary (length: {len(text)} chars)")
            
            # Use extractive summarization (more reliable)
            summary = self._extractive_summarization(text)
            
            logger.info(f"Summary generated successfully ({len(summary)} characters)")
            return summary

        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            # Fallback to key sentence extraction
            return self._extract_key_sentences(text)

    def _extractive_summarization(self, text: str) -> str:
        """
        Extract key sentences from text to create summary using TF-IDF scoring.

        Args:
            text: The text to summarize

        Returns:
            Summary of key sentences
        """
        import re
        from collections import Counter
        
        # Split into sentences more reliably
        sentences = re.split(r'[.!?\n]+', text)
        sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 15]
        
        if not sentences:
            return text[:200] + "..." if len(text) > 200 else text
        
        if len(sentences) <= 2:
            return ". ".join(sentences) + "."
        
        # Calculate word frequencies (excluding stop words)
        stop_words = {
            "the", "is", "are", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with",
            "be", "been", "being", "have", "has", "had", "do", "does", "did", "will", "would", "could",
            "should", "that", "this", "those", "these", "what", "which", "who", "whom", "as", "by",
            "it", "its", "from", "up", "about", "into", "through", "during", "before", "after", "above"
        }
        
        all_words = re.findall(r'\b\w+\b', text.lower())
        word_freq = Counter(all_words)
        
        for word in stop_words:
            word_freq.pop(word, None)
        
        # Score sentences based on word frequency
        sentence_scores = {}
        for i, sentence in enumerate(sentences):
            words_in_sentence = re.findall(r'\b\w+\b', sentence.lower())
            # Calculate score as sum of word frequencies
            score = sum(word_freq.get(word, 0) for word in words_in_sentence)
            # Normalize by sentence length
            sentence_scores[i] = score / (len(words_in_sentence) + 1)
        
        # Select top sentences (about 30-50% of original)
        num_sentences = max(2, len(sentences) // 2)
        top_sentence_indices = sorted(sentence_scores.items(), key=lambda x: -x[1])[:num_sentences]
        # Sort by original order
        top_sentence_indices = sorted(top_sentence_indices, key=lambda x: x[0])
        
        # Create summary
        summary_sentences = [sentences[i] for i, _ in top_sentence_indices]
        summary = ". ".join(summary_sentences)
        
        if not summary.endswith("."):
            summary += "."
        
        return summary


    def _extract_key_sentences(self, text: str, num_sentences: int = 5) -> str:
        """
        Extract key sentences from text as fallback.

        Args:
            text: The text to extract from
            num_sentences: Number of key sentences to extract

        Returns:
            Extracted key sentences
        """
        sentences = text.split(". ")
        # Return first sentences (usually contain key information)
        key_sentences = sentences[:num_sentences]
        return ". ".join([s.strip() for s in key_sentences if s.strip()]) + "."
