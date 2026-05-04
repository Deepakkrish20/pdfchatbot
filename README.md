# PDF AI Assistant - RAG System

A production-ready backend system for PDF-based Q&A and summarization using Retrieval-Augmented Generation (RAG).

## 🎯 Features

- **PDF Text Extraction**: Robust PDF parsing with error handling
- **Intelligent Text Chunking**: Overlapping chunks for context preservation
- **Vector Embeddings**: Sentence transformers for semantic understanding
- **FAISS Vector Store**: Fast similarity search and retrieval
- **RAG-based Q&A**: Question answering grounded in PDF content
- **Document Summarization**: Automatic summary generation
- **CLI Interface**: Simple terminal-based interaction

## 🛠 Tech Stack

- **Python 3.10+**
- **LangChain**: LLM orchestration and RAG implementation
- **FAISS**: Vector database for similarity search
- **Hugging Face**: Embeddings and LLM models
- **PyPDF**: PDF text extraction
- **Transformers**: NLP models
- **python-dotenv**: Configuration management

## 📁 Project Structure

```
pdf_ai_assistant/
├── app/
│   ├── __init__.py           # Package initialization
│   ├── main.py               # CLI interface
│   ├── config.py             # Configuration management
│   ├── pdf_loader.py         # PDF text extraction
│   ├── text_splitter.py      # Text chunking
│   ├── embeddings.py         # Embedding generation
│   ├── vector_store.py       # FAISS vector store
│   ├── qa_chain.py           # RAG Q&A chain
│   └── summarizer.py         # Document summarization
├── data/                     # Sample PDFs directory
├── vector_store/             # FAISS indices (auto-created)
├── requirements.txt          # Python dependencies
├── .env                      # Configuration file
└── README.md                 # This file
```

## 🚀 Setup Instructions

### 1. Prerequisites

- Python 3.10 or higher
- pip package manager
- At least 4GB RAM (8GB+ recommended for LLMs)

### 2. Installation

```bash
# Clone or navigate to project directory
cd pdf_ai_assistant

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download required models (first run)
python -c "
from sentence_transformers import SentenceTransformer
from transformers import pipeline

print('Downloading embedding model...')
SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

print('Downloading summarization model...')
pipeline('summarization', model='facebook/bart-large-cnn')
"
```

### 3. Configuration

Edit `.env` file to customize:

```env
# Model selection
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
LLM_MODEL=HuggingFaceH4/zephyr-7b-beta
SUMMARIZATION_MODEL=facebook/bart-large-cnn

# Text processing
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Retrieval
TOP_K_RETRIEVAL=5

# Device (cpu or cuda)
DEVICE=cpu
```

## 📖 How to Run

### Start the Application

```bash
python app/main.py
```

### Interactive Menu

```
🤖 PDF AI ASSISTANT - RAG System
============================================================
1. Load PDF
2. Ask Question
3. Summarize PDF
4. Exit
============================================================
```

### Step-by-Step Usage

#### 1. Load PDF
- Select option `1`
- Enter path to PDF file (e.g., `data/sample.pdf`)
- System extracts text, creates embeddings, and initializes RAG chain

#### 2. Ask Questions
- Select option `2`
- Type your question
- System retrieves relevant sections and generates answer
- Related document sections are displayed

#### 3. Summarize Document
- Select option `3`
- System generates a concise summary of the PDF

## 💡 Example Workflow

```
$ python app/main.py

✨ Welcome to PDF AI Assistant!

==============================================================
🤖 PDF AI ASSISTANT - RAG System
==============================================================
1. Load PDF
2. Ask Question
3. Summarize PDF
4. Exit
==============================================================
Enter your choice (1-4): 1

============================================================
📄 LOAD PDF
============================================================
Enter PDF file path: data/sample.pdf
Loading PDF from: data/sample.pdf
✅ PDF loaded successfully! (25000 characters)
Splitting text into chunks...
✅ Text split into 25 chunks
Creating vector store...
✅ Vector store created successfully
Initializing QA chain...
✅ QA chain initialized
Initializing summarizer...
✅ Summarizer initialized

✨ All systems ready! You can now ask questions or summarize.

==============================================================
❓ ASK QUESTION
============================================================
Enter your question: What is the main topic of this document?
🔍 Processing your question...

------------------------------------------------------------
Question: What is the main topic of this document?
------------------------------------------------------------
Answer: The document discusses machine learning fundamentals...
📚 Relevant Document Sections:
[Section 1]:
Machine learning is a subset of artificial intelligence that...
------------------------------------------------------------
```

## 🔧 Advanced Configuration

### Using Different Models

**Lighter Models** (faster, lower quality):
```env
EMBEDDING_MODEL=sentence-transformers/paraphrase-MiniLM-L6-v2
SUMMARIZATION_MODEL=t5-small
```

**Heavier Models** (slower, higher quality):
```env
EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2
SUMMARIZATION_MODEL=facebook/bart-base
```

### GPU Support

To enable GPU (CUDA):
```env
DEVICE=cuda
```

In `requirements.txt`, replace `torch` with GPU version:
```
torch-cuda>=2.0.0
```

### Custom Chunk Settings

Adjust for your use case:
```env
# Smaller chunks = more precise but more retrieval
CHUNK_SIZE=500
CHUNK_OVERLAP=100

# Larger chunks = more context but less precise
CHUNK_SIZE=2000
CHUNK_OVERLAP=400
```

## 📊 Performance Notes

- **First Run**: Model downloads (~5-10 minutes depending on internet)
- **PDF Loading**: ~5-30 seconds (depends on file size)
- **Vector Store Creation**: ~30-120 seconds (depends on PDF length)
- **Q&A Response**: ~10-30 seconds (depends on LLM size)
- **Summarization**: ~5-15 seconds

## 🐛 Troubleshooting

### Issue: "Module not found" errors
```bash
pip install -r requirements.txt --upgrade
```

### Issue: Model download fails
Manually download models:
```python
from transformers import AutoModel, AutoTokenizer
AutoTokenizer.from_pretrained("HuggingFaceH4/zephyr-7b-beta")
AutoModel.from_pretrained("HuggingFaceH4/zephyr-7b-beta")
```

### Issue: Out of memory
- Reduce `CHUNK_SIZE`
- Use lighter models
- Use GPU if available

## 📝 Logging

Logs are displayed in terminal. For persistent logs, redirect output:

```bash
python app/main.py > logs.txt 2>&1
```

## 🔐 Security Notes

- `.env` file is never committed (add to `.gitignore`)
- API keys in `.env` are kept secure
- No data is sent externally (all local processing)
- PDF files are processed locally

## 📚 Code Quality

- ✅ Type hints on all functions
- ✅ Comprehensive docstrings
- ✅ Proper error handling
- ✅ Modular architecture
- ✅ Logging throughout
- ✅ Production-ready structure

## 🎓 Learn More

- [LangChain Documentation](https://python.langchain.com/)
- [FAISS Documentation](https://github.com/facebookresearch/faiss)
- [Hugging Face Models](https://huggingface.co/models)
- [Sentence Transformers](https://www.sbert.net/)

## 📄 License

This project is open source and available under the MIT License.

## ✉️ Support

For issues or improvements, please create an issue or pull request.

---

**Built with ❤️ for AI enthusiasts**
