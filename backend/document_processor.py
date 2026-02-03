"""PDF document processing and text chunking."""
from typing import List, Dict
from pathlib import Path
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from backend.config import settings


class PDFProcessor:
    """Handles PDF text extraction and chunking."""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def extract_text_from_pdf(self, pdf_path: Path) -> List[Dict[str, any]]:
        """
        Extract text from PDF with page metadata.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of dictionaries containing page text and metadata
        """
        try:
            reader = PdfReader(str(pdf_path))
            pages_data = []
            
            for page_num, page in enumerate(reader.pages, start=1):
                text = page.extract_text()
                if text.strip():  # Only include pages with content
                    pages_data.append({
                        "text": text,
                        "page": page_num,
                        "source": pdf_path.name
                    })
            
            return pages_data
        
        except Exception as e:
            raise ValueError(f"Error processing PDF {pdf_path.name}: {str(e)}")
    
    def chunk_documents(self, pages_data: List[Dict[str, any]]) -> List[Document]:
        """
        Split page text into chunks with metadata.
        
        Args:
            pages_data: List of page dictionaries from extract_text_from_pdf
            
        Returns:
            List of LangChain Document objects with chunks and metadata
        """
        documents = []
        
        for page_data in pages_data:
            # Split the page text into chunks
            chunks = self.text_splitter.split_text(page_data["text"])
            
            # Create Document objects with metadata
            for chunk_idx, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "source": page_data["source"],
                        "page": page_data["page"],
                        "chunk": chunk_idx
                    }
                )
                documents.append(doc)
        
        return documents
    
    def process_pdf(self, pdf_path: Path) -> List[Document]:
        """
        Complete pipeline: extract text and chunk it.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of chunked Document objects ready for embedding
        """
        pages_data = self.extract_text_from_pdf(pdf_path)
        documents = self.chunk_documents(pages_data)
        return documents
