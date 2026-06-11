"""
Chat Service for EduFlow
Handles user conversations with Knowledge Base
Searches documents and provides conversational answers using LLM
"""

class ChatService:
    """
    Chat Service - Search KB and answer user questions
    Combines Knowledge Base search with LLM for conversational responses
    """
    
    def __init__(self, knowledge_base, llm):
        """
        Initialize Chat Service
        
        Args:
            knowledge_base: KnowledgeBase instance
            llm: Pre-configured LLM instance (created in app.py)
        """
        self.kb = knowledge_base
        self.llm = llm
    
    def chat(self, user_message: str, user_id: str = "default_user", k: int = 3) -> dict:
        """
        Process user message and return conversational answer
        
        Args:
            user_message: User's question or message
            user_id: User ID for tracking
            k: Number of KB chunks to retrieve (default: 3)
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            # Step 1: Search Knowledge Base
            context = self.kb.search(user_message, k=k)
            
            if context.startswith("Error"):
                return {
                    "success": False,
                    "message": "Could not search knowledge base",
                    "error": context
                }
            
            # Step 2: Check if relevant content found
            if context.startswith("No relevant"):
                return {
                    "success": True,
                    "message": context,
                    "response": "I couldn't find relevant information in your documents about that topic. Please upload documents containing this information.",
                    "user_id": user_id
                }
            
            # Step 3: Build prompt for LLM
            prompt = f"""You are a helpful study assistant. Based on the documents provided, answer the user's question.

DOCUMENT CONTENT:
{context}

USER QUESTION:
{user_message}

INSTRUCTIONS:
- Answer ONLY based on the document content above
- Be clear and concise
- If the answer is not in the documents, say so clearly
- Do not use general knowledge, only what's in the documents"""
            
            # Step 4: Call LLM
            response = self.llm.invoke(prompt)
            
            # Step 5: Extract response content
            response_text = response.content if hasattr(response, 'content') else str(response)
            
            return {
                "success": True,
                "response": response_text,
                "context_used": f"Retrieved {k} relevant chunks from documents",
                "user_id": user_id
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Error processing chat message"
            }
    
    def search_only(self, query: str, k: int = 3) -> dict:
        """
        Search Knowledge Base only (without LLM processing)
        Returns raw document chunks
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            Dictionary with search results
        """
        try:
            results = self.kb.search(query, k=k)
            
            return {
                "success": True,
                "query": query,
                "results": results,
                "chunks_retrieved": k
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Error searching knowledge base"
            }
    
    def get_service_info(self) -> dict:
        """Get information about Chat Service"""
        return {
            "name": "ChatService",
            "description": "Search Knowledge Base and provide conversational answers",
            "capabilities": [
                "Search documents",
                "Answer questions from documents",
                "Process with LLM for conversational responses"
            ],
            "llm_model": "llama-2-7b-chat"
        }