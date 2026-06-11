"""
Knowledge Base Module for EduFlow
Extracted and adapted from existing chat model code
Handles document embedding and semantic search using FAISS
ONLY: Load index, search, retrieve - NO LLM, NO Agent, NO Tools
"""

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path
from config import Config


class KnowledgeBase:
    """
    Knowledge Base for EduFlow
    Manages FAISS vector store and semantic search
    Based on existing RAG implementation
    """
    
    def __init__(self, index_path=Config.FAISS_INDEX_PATH, model_name=Config.EMBEDDING_MODEL):
        """
        Initialize Knowledge Base with FAISS vector store
        
        Args:
            index_path: Path where FAISS index is stored
            model_name: HuggingFace embedding model name
        """
        self.index_path = index_path
        self.model_name = model_name
        
        # Initialize embeddings (same as your code)
        try:
            import torch
            device = "cuda" if torch.cuda.is_available() else "cpu"
        except Exception:
            # torch not available, default to cpu
            device = "cpu"
        self.embeddings = HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs={
                "device": device
            }
        )

        # FAISS vector store (will be loaded or created)
        self.vectorstore = None
        self.retriever = None
        
        # Create directory if needed
        Path(index_path).mkdir(parents=True, exist_ok=True)
        
        # Try to load existing FAISS index
        self._load_faiss_index()
    
    def _load_faiss_index(self):
        """
        Load existing FAISS index from disk
        Same approach as your code: FAISS.load_local()
        """
        try:
            self.vectorstore = FAISS.load_local(
                self.index_path,
                self.embeddings,
                allow_dangerous_deserialization=True
            )
            # Create retriever from vectorstore (k=3 as in your code)
            self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 3})
            print(f"[OK] Loaded FAISS index from {self.index_path}")
            print(f"[OK] Retriever configured with k=3")
        except Exception as e:
            # Log the error but continue; vectorstore will be created later when adding docs
            print(f"[WARN] Could not load existing FAISS index: {str(e)}")
            self.vectorstore = None
            self.retriever = None
    
    def search(self, query, k=3):
        """
        Search knowledge base for relevant documents
        Uses FAISS retriever (same as your retrieve_university_info function)
        
        Args:
            query: Search query string
            k: Number of results to return (default: 3, same as your code)
            
        Returns:
            Concatenated document content from top k results
        """
        if self.vectorstore is None:
            return "Error: No documents indexed yet. Please add documents first."
        
        try:
            # Use retriever to search (same as your code)
            docs = self.retriever.invoke(query)
            
            if not docs:
                return f"No relevant documents found for '{query}'"
            
            # Concatenate results (same as your retrieve_university_info function)
            result = "\n\n".join([d.page_content for d in docs])
            return result
        
        except Exception as e:
            return f"Error during search: {str(e)}"
    
    def search_with_k_parameter(self, query, k=3):
        """
        Search with custom k parameter
        Allows flexibility in number of results
        
        Args:
            query: Search query string
            k: Number of results to return
            
        Returns:
            Concatenated document content
        """
        if self.vectorstore is None:
            return "Error: No documents indexed yet."
        
        try:
            # Create temporary retriever with custom k
            retriever = self.vectorstore.as_retriever(search_kwargs={"k": k})
            docs = retriever.invoke(query)
            
            if not docs:
                return f"No relevant documents found for '{query}'"
            
            result = "\n\n".join([d.page_content for d in docs])
            return result
        
        except Exception as e:
            return f"Error during search: {str(e)}"
    
    def retrieve_documents(self, query):
        """
        Retrieve raw documents (not concatenated)
        Useful if you need to work with individual documents
        
        Args:
            query: Search query string
            
        Returns:
            List of document objects
        """
        if self.vectorstore is None:
            return []
        
        try:
            docs = self.retriever.invoke(query)
            return docs
        except Exception as e:
            print(f"Error retrieving documents: {str(e)}")
            return []
    
    def add_documents(self, file_path):
        """
        Process a file (PDF or TXT) and add it to the FAISS index.
        
        Args:
            file_path: Path to the file to process
            
        Returns:
            Dictionary with success status, message, and chunks_created
        """
        try:
            # 1. Load document
            file_extension = file_path.rsplit('.', 1)[1].lower()
            if file_extension == 'pdf':
                loader = PyPDFLoader(file_path)
            elif file_extension == 'txt':
                loader = TextLoader(file_path, encoding='utf-8')
            else:
                return {"success": False, "message": f"Unsupported file extension: {file_extension}", "chunks_created": 0}
            
            docs = loader.load()
            
            # 2. Split document into chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=700,
                chunk_overlap=100
            )
            chunks = text_splitter.split_documents(docs)
            
            # 3. Add to vectorstore
            result = self.add_documents_from_vectorstore(chunks)
            
            if result.get("success"):
                result["chunks_created"] = len(chunks)
            else:
                result["chunks_created"] = 0
            
            return result
            
        except Exception as e:
            print(f"Error processing document: {str(e)}")
            return {"success": False, "message": f"Error processing document: {str(e)}", "chunks_created": 0}

    def add_documents_from_vectorstore(self, documents):
        """
        Add documents to existing FAISS vectorstore
        Use this if you've prepared documents elsewhere
        
        Args:
            documents: List of document objects to add
            
        Returns:
            Success/error message
        """
        try:
            if self.vectorstore is None:
                # Create new vectorstore if doesn't exist
                self.vectorstore = FAISS.from_documents(documents, self.embeddings)
                print(f"[OK] Created new FAISS vectorstore")
            else:
                # Add to existing
                self.vectorstore.add_documents(documents)
                print(f"[OK] Added documents to existing vectorstore")
            
            # Save to disk
            self.vectorstore.save_local(self.index_path)
            
            # Recreate retriever
            self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 3})
            
            return {
                "success": True,
                "message": f"Successfully added {len(documents)} documents",
                "documents_added": len(documents)
            }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"Error adding documents: {str(e)}"
            }
    
    def save_vectorstore(self):
        """
        Save current FAISS vectorstore to disk
        Same approach as your code
        """
        if self.vectorstore is not None:
            try:
                self.vectorstore.save_local(self.index_path)
                print(f"[OK] Saved FAISS vectorstore to {self.index_path}")
            except Exception as e:
                print(f"Error saving vectorstore: {str(e)}")
    
    def get_vectorstore_info(self):
        """
        Get information about current vectorstore
        
        Returns:
            Dictionary with vectorstore metadata
        """
        if self.vectorstore is None:
            return {
                "status": "No documents loaded",
                "index_path": self.index_path,
                "model": self.model_name,
                "retriever": None
            }
        
        return {
            "status": "Active",
            "index_path": self.index_path,
            "model": self.model_name,
            "retriever_k": 3,
            "documents_indexed": "Unknown (FAISS doesn't expose count directly)"
        }
    
    def get_embeddings_model(self):
        """
        Get the embeddings model object
        Useful if other components need to use the same model
        
        Returns:
            HuggingFaceEmbeddings object
        """
        return self.embeddings
    
    def get_vectorstore(self):
        """
        Get the raw FAISS vectorstore object
        Useful if you need direct access for advanced operations
        
        Returns:
            FAISS vectorstore object or None
        """
        return self.vectorstore


# ===================================================================
# Example Usage (for testing)
# ===================================================================

if __name__ == "__main__":
    print("🎓 EduFlow Knowledge Base Module")
    print("=" * 60)
    
    # Initialize KB
    kb = KnowledgeBase(
        index_path="backend/faiss_index",
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    
    # Check status
    print("\nKB Status:")
    print(kb.get_vectorstore_info())
    
    # Example search (if documents exist)
    print("\n" + "=" * 60)
    print("Example search (if documents are indexed):")
    print("=" * 60)
    
    test_query = "photosynthesis"
    print(f"\nSearching for: '{test_query}'")
    results = kb.search(test_query, k=3)
    print(f"\nResults:\n{results}")