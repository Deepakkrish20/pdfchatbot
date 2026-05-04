"""Main CLI interface for PDF AI Assistant."""

import logging
import sys
from pathlib import Path
from typing import Optional

# Add parent directory to path to support direct execution
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import (
    ensure_directories,
    EMBEDDING_MODEL,
    LLM_MODEL,
    SUMMARIZATION_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    TOP_K_RETRIEVAL,
    VECTOR_STORE_DIR,
    DEFAULT_PDF_PATH,
)
from app.pdf_loader import load_pdf
from app.text_splitter import split_text_into_chunks
from app.vector_store import VectorStoreManager
from app.qa_chain import RAGChain
from app.summarizer import DocumentSummarizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


class PDFAssistantCLI:
    """Command-line interface for PDF AI Assistant."""

    def __init__(self):
        """Initialize the CLI application."""
        self.vector_store_manager: Optional[VectorStoreManager] = None
        self.rag_chain: Optional[RAGChain] = None
        self.summarizer: Optional[DocumentSummarizer] = None
        self.pdf_text: Optional[str] = None
        ensure_directories()

    def load_pdf(self) -> None:
        """Load a PDF file and initialize RAG components."""
        print("\n" + "=" * 60)
        sys.stdout.flush()
        print("📄 LOAD PDF")
        sys.stdout.flush()
        print("=" * 60)
        sys.stdout.flush()

        # First try to auto-load sample.pdf
        pdf_path = None
        if DEFAULT_PDF_PATH.exists():
            print(f"Found: {DEFAULT_PDF_PATH}")
            sys.stdout.flush()
            auto_load = input("Auto-load sample.pdf? (y/n): ").strip().lower()
            if auto_load == "y" or auto_load == "":
                pdf_path = str(DEFAULT_PDF_PATH)
                print("✅ Using sample.pdf\n")
                sys.stdout.flush()

        # If not auto-loaded, ask for path
        if not pdf_path:
            pdf_path = input("Enter PDF file path: ").strip()

        if not pdf_path:
            print("❌ Error: PDF path cannot be empty")
            sys.stdout.flush()
            return

        try:
            # Load PDF
            print(f"Loading PDF from: {pdf_path}")
            sys.stdout.flush()
            self.pdf_text = load_pdf(pdf_path)

            if not self.pdf_text:
                print("❌ Error: No text extracted from PDF")
                sys.stdout.flush()
                return

            print(f"✅ PDF loaded successfully! ({len(self.pdf_text)} characters)")
            sys.stdout.flush()

            # Split text into chunks
            print(f"Splitting text into chunks (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})...")
            sys.stdout.flush()
            text_chunks = split_text_into_chunks(
                self.pdf_text, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
            )
            print(f"✅ Text split into {len(text_chunks)} chunks")
            sys.stdout.flush()

            # Initialize vector store
            print("Creating embeddings and vector store...")
            sys.stdout.flush()
            store_path = VECTOR_STORE_DIR / "faiss_index"
            self.vector_store_manager = VectorStoreManager(
                embedding_model=EMBEDDING_MODEL, store_path=store_path
            )
            self.vector_store_manager.create_vector_store(text_chunks)
            print("✅ Vector store created successfully")
            sys.stdout.flush()
            print(f"   → {len(text_chunks)} embeddings stored")
            sys.stdout.flush()
            print(f"   → Retrieval set to top-k={TOP_K_RETRIEVAL}")
            sys.stdout.flush()

            # Initialize RAG chain
            print("Initializing QA chain...")
            sys.stdout.flush()
            self.rag_chain = RAGChain(
                self.vector_store_manager, llm_model=LLM_MODEL
            )
            print("✅ QA chain initialized (strict RAG mode enabled)")
            sys.stdout.flush()

            # Initialize summarizer
            print("Initializing summarizer...")
            sys.stdout.flush()
            self.summarizer = DocumentSummarizer(model_name=SUMMARIZATION_MODEL)
            print("✅ Summarizer initialized")
            sys.stdout.flush()

            print("\n" + "🟢" * 30)
            sys.stdout.flush()
            print("✨ PDF LOADED SUCCESSFULLY - SESSION ACTIVE ✨")
            sys.stdout.flush()
            print("🟢" * 30)
            sys.stdout.flush()
            print("You can now:")
            sys.stdout.flush()
            print("  • Ask multiple questions")
            sys.stdout.flush()
            print("  • Get summaries")
            sys.stdout.flush()
            print("  • Load a new PDF anytime")
            sys.stdout.flush()
            print("=" * 60 + "\n")
            sys.stdout.flush()

        except FileNotFoundError as e:
            print(f"❌ Error: {e}")
            sys.stdout.flush()
        except Exception as e:
            print(f"❌ Error loading PDF: {e}")
            sys.stdout.flush()
            logger.exception("Error loading PDF")

    def ask_question(self) -> None:
        """Ask a question about the loaded PDF."""
        print("\n" + "=" * 60)
        sys.stdout.flush()
        print("❓ ASK QUESTION")
        sys.stdout.flush()
        print("=" * 60)
        sys.stdout.flush()

        if self.rag_chain is None:
            print("❌ Error: Please load a PDF first (Option 1)")
            sys.stdout.flush()
            return

        question = input("Enter your question: ").strip()

        if not question:
            print("❌ Error: Question cannot be empty")
            sys.stdout.flush()
            return

        try:
            print("\n🔍 Processing your question...")
            sys.stdout.flush()
            print(f"   → Searching for relevant content (top-k={TOP_K_RETRIEVAL})...")
            sys.stdout.flush()
            result = self.rag_chain.query(question)

            # Ensure we have an answer
            if not result or not result.get("answer"):
                print("❌ No answer available")
                sys.stdout.flush()
                return

            print("\n" + "-" * 60)
            sys.stdout.flush()
            print(f"❓ Question: {question}")
            sys.stdout.flush()
            print("-" * 60)
            sys.stdout.flush()
            answer = result['answer'].strip()
            if answer:
                print(f"📝 Answer: {answer}\n")
                sys.stdout.flush()
            else:
                print(f"📝 Answer: Answer not found in document\n")
                sys.stdout.flush()

            if result.get("found") and result.get("source_documents"):
                print("📚 Relevant Document Sections:")
                sys.stdout.flush()
                print("-" * 60)
                sys.stdout.flush()
                for i, doc in enumerate(result["source_documents"], 1):
                    preview = doc[:300] + "..." if len(doc) > 300 else doc
                    print(f"\n[Section {i}]:")
                    sys.stdout.flush()
                    print(preview)
                    sys.stdout.flush()

            print("\n" + "-" * 60 + "\n")
            sys.stdout.flush()

        except Exception as e:
            print(f"❌ Error processing question: {e}")
            sys.stdout.flush()
            logger.exception("Error processing question")

    def summarize_pdf(self) -> None:
        """Summarize the loaded PDF."""
        print("\n" + "=" * 60)
        sys.stdout.flush()
        print("📝 SUMMARIZE PDF")
        sys.stdout.flush()
        print("=" * 60)
        sys.stdout.flush()

        if self.summarizer is None or self.pdf_text is None:
            print("❌ Error: Please load a PDF first (Option 1)")
            sys.stdout.flush()
            return

        try:
            print("🔄 Generating summary...")
            sys.stdout.flush()
            print("(This may take a moment...)")
            sys.stdout.flush()
            
            summary = self.summarizer.summarize(self.pdf_text)

            if not summary:
                print("❌ Error: Could not generate summary")
                sys.stdout.flush()
                return

            print("\n" + "-" * 60)
            sys.stdout.flush()
            print("SUMMARY:")
            sys.stdout.flush()
            print("-" * 60)
            sys.stdout.flush()
            print(summary)
            sys.stdout.flush()
            print("-" * 60)
            sys.stdout.flush()
            print()
            sys.stdout.flush()

        except ValueError as e:
            print(f"❌ Error: {e}")
            sys.stdout.flush()
        except Exception as e:
            print(f"❌ Error summarizing PDF: {e}")
            sys.stdout.flush()
            logger.exception("Error summarizing PDF")

    def display_menu(self) -> None:
        """Display the main menu."""
        print("\n" + "=" * 60)
        sys.stdout.flush()
        print("🤖 PDF AI ASSISTANT - RAG System")
        sys.stdout.flush()
        print("=" * 60)
        sys.stdout.flush()
        print("  [1] 📄 Load PDF Document")
        sys.stdout.flush()
        print("  [2] ❓ Ask Question about PDF")
        sys.stdout.flush()
        print("  [3] 📑 Summarize PDF Document")
        sys.stdout.flush()
        print("  [4] ❌ Exit Application")
        sys.stdout.flush()
        print("=" * 60)
        sys.stdout.flush()

    def run(self) -> None:
        """Run the CLI application."""
        logger.info("Starting PDF AI Assistant CLI")
        print("\n✨ Welcome to PDF AI Assistant!")
        sys.stdout.flush()
        print("📖 Powered by RAG (Retrieval-Augmented Generation)\n")
        sys.stdout.flush()

        while True:
            try:
                self.display_menu()
                sys.stdout.flush()
                choice = input("Enter your choice (1-4): ").strip()

                if choice == "1":
                    self.load_pdf()
                elif choice == "2":
                    self.ask_question()
                elif choice == "3":
                    self.summarize_pdf()
                elif choice == "4":
                    print("\n👋 Thank you for using PDF AI Assistant!")
                    sys.stdout.flush()
                    logger.info("Exiting PDF AI Assistant")
                    break
                else:
                    print("❌ Invalid choice. Please enter 1-4.\n")
                    sys.stdout.flush()
                    
            except KeyboardInterrupt:
                print("\n\n👋 Interrupted by user")
                sys.stdout.flush()
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                sys.stdout.flush()
                logger.exception("Error in main loop")
                continue



def main() -> None:
    """Main entry point."""
    try:
        cli = PDFAssistantCLI()
        cli.run()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user")
        logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        logger.exception("Fatal error in main")
        sys.exit(1)


if __name__ == "__main__":
    main()
