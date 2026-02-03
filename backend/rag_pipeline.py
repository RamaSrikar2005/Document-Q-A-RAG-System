"""RAG pipeline for question answering with source citations."""
from typing import List, Dict
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from backend.config import settings
from backend.vector_store import get_vector_store


class RAGPipeline:
    """Retrieval-Augmented Generation pipeline for Q&A."""
    
    def __init__(self):
        # Choose LLM based on provider
        if settings.llm_provider == "gemini":
            from langchain_google_genai import ChatGoogleGenerativeAI
            self.llm = ChatGoogleGenerativeAI(
                model=settings.llm_model,
                google_api_key=settings.google_api_key,
                temperature=0.7
            )
        else:  # openai
            from langchain_openai import ChatOpenAI
            self.llm = ChatOpenAI(
                model=settings.llm_model,
                openai_api_key=settings.openai_api_key,
                temperature=0.7
            )
        
        self.vector_store = get_vector_store()
    
    def _format_context(self, documents: List[Document]) -> str:
        """Format retrieved documents into context string."""
        context_parts = []
        
        for idx, doc in enumerate(documents, 1):
            source = doc.metadata.get("source", "Unknown")
            page = doc.metadata.get("page", "?")
            content = doc.page_content
            
            context_parts.append(
                f"[Source {idx}: {source}, Page {page}]\n{content}\n"
            )
        
        return "\n".join(context_parts)
    
    def _create_prompt(self, query: str, context: str) -> List:
        """Create the prompt messages for the LLM."""
        system_message = SystemMessage(content="""You are a helpful AI assistant that answers questions based on provided document context.

IMPORTANT INSTRUCTIONS:
1. Answer the question using ONLY the information from the provided context
2. If the context doesn't contain enough information to answer the question, say so clearly
3. Cite your sources by mentioning the source number (e.g., "According to Source 1...")
4. Be concise but comprehensive
5. Do not make up information or use external knowledge

Format your answer clearly and cite sources appropriately.""")
        
        human_message = HumanMessage(content=f"""Context from documents:
{context}

Question: {query}

Please provide a well-structured answer based on the context above.""")
        
        return [system_message, human_message]
    
    def query(self, question: str) -> Dict[str, any]:
        """
        Process a question and return an answer with sources.
        
        Args:
            question: The user's question
            
        Returns:
            Dictionary containing answer and source documents
        """
        # Retrieve relevant documents
        retrieved_docs = self.vector_store.similarity_search(
            question,
            k=settings.top_k_results
        )
        
        if not retrieved_docs:
            return {
                "answer": "I don't have any documents to answer this question. Please upload relevant documents first.",
                "sources": []
            }
        
        # Format context
        context = self._format_context(retrieved_docs)
        
        # Create prompt
        messages = self._create_prompt(question, context)
        
        # Get LLM response
        response = self.llm.invoke(messages)
        answer = response.content
        
        # Format sources for response
        sources = []
        for doc in retrieved_docs:
            sources.append({
                "source": doc.metadata.get("source", "Unknown"),
                "page": doc.metadata.get("page", "?"),
                "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
            })
        
        return {
            "answer": answer,
            "sources": sources
        }
