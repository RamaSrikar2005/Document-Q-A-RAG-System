# Document Q&A System - RAG Application

A production-ready Retrieval-Augmented Generation (RAG) system for intelligent document question-answering with source citations.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.128-green)
![LangChain](https://img.shields.io/badge/LangChain-1.2-orange)

## 🎯 Project Overview

An AI-powered document Q&A system that allows users to upload PDFs, ask questions, and receive accurate answers with source citations. Built using modern RAG architecture with LangChain, FAISS vector database, and Google Gemini/OpenAI LLMs.

## ✨ Key Features

- **📄 PDF Upload & Processing**: Extract and chunk documents intelligently
- **🤖 AI-Powered Q&A**: Get accurate answers grounded in your documents
- **📚 Source Citations**: Every answer includes references to source pages
- **🎨 Premium UI**: Modern dark theme with glassmorphism and smooth animations
- **🔄 Multi-LLM Support**: Works with both OpenAI and Google Gemini
- **💾 Vector Storage**: FAISS and ChromaDB support for efficient retrieval
- **🆓 Free Tier Option**: Local embeddings + Gemini API for zero-cost operation

## 🏗️ Architecture

```
Frontend (Vanilla JS) → FastAPI Backend → LangChain RAG Pipeline
                                        ↓
                            Vector Store (FAISS/ChromaDB)
                                        ↓
                            LLM (Gemini/OpenAI)
```

### Tech Stack

**Backend:**
- FastAPI - Modern Python web framework
- LangChain - RAG orchestration framework
- FAISS - Vector similarity search
- PyPDF - PDF text extraction
- Pydantic - Data validation

**Frontend:**
- Vanilla JavaScript (ES6+)
- CSS3 with glassmorphism effects
- Responsive design

**AI/ML:**
- Google Gemini 2.0 Flash / OpenAI GPT-4
- HuggingFace Sentence Transformers (local embeddings)
- LangChain for prompt engineering

## 🚀 Setup & Installation

### Prerequisites
- Python 3.13+
- Virtual environment
- API key (Google Gemini or OpenAI)

### Installation Steps

```bash
# Clone the repository
git clone https://github.com/yourusername/document-qa-system.git
cd document-qa-system

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env and add your API keys

# Run the server
python -m uvicorn backend.api:app --reload --port 8000
```

### Configuration

Edit `.env` file:
```env
# Choose your LLM provider
LLM_PROVIDER=gemini  # or "openai"

# API Keys
GOOGLE_API_KEY=your_gemini_api_key
OPENAI_API_KEY=your_openai_api_key

# Model Configuration
LLM_MODEL=gemini-2.0-flash
EMBEDDING_MODEL=local  # Free local embeddings

# Vector Database
VECTOR_DB=faiss  # or "chromadb"
```

## 📖 Usage

1. **Start the server**: `uvicorn backend.api:app --reload --port 8000`
2. **Open the frontend**: Navigate to `frontend/index.html` in your browser
3. **Upload PDFs**: Click "Choose File" and upload your documents
4. **Ask Questions**: Type your question and get AI-powered answers with citations

## 🎨 UI Highlights

- **Dark Theme**: Professional dark mode with vibrant accents
- **Glassmorphism**: Modern frosted glass effects
- **Smooth Animations**: Micro-interactions for better UX
- **Responsive Design**: Works on desktop and mobile
- **Real-time Feedback**: Loading states and error handling

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/upload` | POST | Upload and process PDF documents |
| `/query` | POST | Ask questions about uploaded documents |
| `/documents` | GET | List all uploaded documents |
| `/documents/{id}` | DELETE | Delete a specific document |

## 📊 Project Structure

```
document-qa-system/
├── backend/
│   ├── api.py              # FastAPI endpoints
│   ├── config.py           # Configuration management
│   ├── document_processor.py  # PDF processing
│   ├── vector_store.py     # Vector database management
│   └── rag_pipeline.py     # RAG orchestration
├── frontend/
│   ├── index.html          # Main UI
│   ├── styles.css          # Styling
│   └── app.js              # Frontend logic
├── data/
│   ├── uploads/            # Uploaded PDFs
│   └── vector_store/       # Vector embeddings
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 🎓 Key Technical Achievements

1. **RAG Implementation**: Built complete retrieval-augmented generation pipeline
2. **Vector Search**: Implemented efficient similarity search with FAISS
3. **Multi-Provider Support**: Abstracted LLM interface for OpenAI/Gemini
4. **Singleton Pattern**: Optimized resource management for vector stores
5. **Error Handling**: Comprehensive error handling and user feedback
6. **Modern UI/UX**: Premium design with attention to detail

## 🔐 Security Considerations

- API keys stored in `.env` (not committed to Git)
- CORS configured for production
- Input validation with Pydantic
- Secure file upload handling

## 🚧 Future Enhancements

- [ ] User authentication and authorization
- [ ] Multi-user document management
- [ ] Support for more file formats (DOCX, TXT, etc.)
- [ ] Conversation history and context
- [ ] Advanced search filters
- [ ] Deployment to cloud (AWS/GCP/Azure)

## 📝 License

MIT License - feel free to use this project for learning and portfolio purposes.

## 👤 Author

**Your Name**
- GitHub: [@yourusername](https://github.com/yourusername)
- LinkedIn: [Your LinkedIn](https://linkedin.com/in/yourprofile)
- Portfolio: [yourportfolio.com](https://yourportfolio.com)

## 🙏 Acknowledgments

- LangChain for the RAG framework
- FastAPI for the excellent web framework
- Google Gemini / OpenAI for LLM APIs
- HuggingFace for embedding models

---

**⭐ If you found this project helpful, please give it a star!**
