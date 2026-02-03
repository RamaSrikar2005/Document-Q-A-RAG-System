"""Vector store management with FAISS and ChromaDB support."""
from typing import List, Optional
from abc import ABC, abstractmethod
from pathlib import Path
from langchain_core.documents import Document
from backend.config import settings


def get_embeddings():
    """Get embeddings based on configuration."""
    if settings.embedding_model == "local":
        # Use free local embeddings (HuggingFace)
        from langchain_community.embeddings import HuggingFaceEmbeddings
        return HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",  # Fast, lightweight model
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
    elif settings.llm_provider == "gemini":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        return GoogleGenerativeAIEmbeddings(
            model=settings.embedding_model,
            google_api_key=settings.google_api_key
        )
    else:  # openai
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(
            model=settings.embedding_model,
            openai_api_key=settings.openai_api_key
        )


class VectorStoreManager(ABC):
    """Abstract base class for vector store implementations."""
    
    @abstractmethod
    def add_documents(self, documents: List[Document], doc_id: str):
        """Add documents to the vector store."""
        pass
    
    @abstractmethod
    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        """Search for similar documents."""
        pass
    
    @abstractmethod
    def delete_documents(self, doc_id: str):
        """Delete documents by document ID."""
        pass


class FAISSVectorStore(VectorStoreManager):
    """FAISS-based vector store implementation."""
    
    def __init__(self):
        self.embeddings = get_embeddings()
        
        from langchain_community.vectorstores import FAISS
        self.store_path = settings.vector_store_dir / "faiss_index"
        self.vectorstore: Optional[FAISS] = None
        self._load_or_create()
    
    def _load_or_create(self):
        """Load existing index or create new one."""
        from langchain_community.vectorstores import FAISS
        if self.store_path.exists():
            try:
                self.vectorstore = FAISS.load_local(
                    str(self.store_path),
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            except Exception:
                # If loading fails, create new
                self.vectorstore = None
    
    def add_documents(self, documents: List[Document], doc_id: str):
        """Add documents to FAISS index."""
        from langchain_community.vectorstores import FAISS
        
        # Add doc_id to metadata
        for doc in documents:
            doc.metadata["doc_id"] = doc_id
        
        if self.vectorstore is None:
            # Create new vectorstore
            self.vectorstore = FAISS.from_documents(documents, self.embeddings)
        else:
            # Add to existing vectorstore
            self.vectorstore.add_documents(documents)
        
        # Save to disk
        self.vectorstore.save_local(str(self.store_path))
    
    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        """Search for similar documents in FAISS."""
        if self.vectorstore is None:
            return []
        
        results = self.vectorstore.similarity_search(query, k=k)
        return results
    
    def delete_documents(self, doc_id: str):
        """Delete documents by doc_id from FAISS."""
        from langchain_community.vectorstores import FAISS
        
        # FAISS doesn't support direct deletion, so we need to rebuild
        if self.vectorstore is None:
            return
        
        # Get all documents
        all_docs = self.vectorstore.docstore._dict
        
        # Filter out documents with matching doc_id
        remaining_docs = [
            doc for doc in all_docs.values()
            if doc.metadata.get("doc_id") != doc_id
        ]
        
        if remaining_docs:
            # Rebuild vectorstore with remaining documents
            self.vectorstore = FAISS.from_documents(remaining_docs, self.embeddings)
            self.vectorstore.save_local(str(self.store_path))
        else:
            # No documents left, delete the index
            self.vectorstore = None
            if self.store_path.exists():
                import shutil
                shutil.rmtree(self.store_path)


class ChromaDBVectorStore(VectorStoreManager):
    """ChromaDB-based vector store implementation."""
    
    def __init__(self):
        self.embeddings = get_embeddings()
        
        from langchain_community.vectorstores import Chroma
        self.persist_directory = str(settings.vector_store_dir / "chroma_db")
        self.collection_name = "documents"
        self.vectorstore = Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embeddings,
            persist_directory=self.persist_directory
        )
    
    def add_documents(self, documents: List[Document], doc_id: str):
        """Add documents to ChromaDB."""
        # Add doc_id to metadata
        for doc in documents:
            doc.metadata["doc_id"] = doc_id
        
        self.vectorstore.add_documents(documents)
    
    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        """Search for similar documents in ChromaDB."""
        results = self.vectorstore.similarity_search(query, k=k)
        return results
    
    def delete_documents(self, doc_id: str):
        """Delete documents by doc_id from ChromaDB."""
        # ChromaDB supports deletion by metadata filter
        self.vectorstore.delete(where={"doc_id": doc_id})

# Global singleton instance
_vector_store_instance = None


def get_vector_store() -> VectorStoreManager:
    """Factory function to get the configured vector store (singleton)."""
    global _vector_store_instance
    
    if _vector_store_instance is None:
        if settings.vector_db == "chromadb":
            _vector_store_instance = ChromaDBVectorStore()
        else:
            _vector_store_instance = FAISSVectorStore()
    
    return _vector_store_instance
