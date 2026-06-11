"""
Quiz Service for EduFlow
Generates quiz questions from Knowledge Base content using LLM
"""

import json


class QuizService:
    """
    Quiz Service - Generate quiz questions from documents
    Uses Knowledge Base for context and LLM for question generation
    """
    
    def __init__(self, knowledge_base, llm, progress_database):
        """
        Initialize Quiz Service
        
        Args:
            knowledge_base: KnowledgeBase instance
            llm: Pre-configured LLM instance (created in app.py)
            progress_database: ProgressDatabase instance
        """
        self.kb = knowledge_base
        self.llm = llm
        self.db = progress_database
    
    def generate_quiz(self, user_id: str, topic: str, k: int = 5, num_questions: int = 7) -> dict:
        """
        Generate a quiz consisting of *num_questions* multiple‑choice questions on a specific topic.
        
        Args:
            user_id: User ID for tracking.
            topic: Topic for quiz questions.
            k: Number of KB chunks to use for context (default: 5).
            num_questions: How many questions to generate (default: 7).
        
        Returns:
            Dictionary with ``questions`` – a list of question objects – and ``topic``.
        """
        import random
        from langchain_openai import ChatOpenAI
        
        try:
            # Fetch more chunks and shuffle paragraphs for variety
            if hasattr(self.kb, "search_with_k_parameter"):
                context = self.kb.search_with_k_parameter(topic, k=15)
            else:
                context = self.kb.search(topic, k=k)
                
            if context.startswith("Error"):
                return {"success": False, "error": "Could not search knowledge base", "message": context}
            if context.startswith("No relevant"):
                return {"success": False, "error": "No relevant content found", "message": f"Could not find content about '{topic}' in your documents"}
            
            # Shuffle the context paragraphs so the LLM sees them in a different order each time
            paragraphs = [p.strip() for p in context.split("\n\n") if p.strip()]
            random.shuffle(paragraphs)
            shuffled_context = "\n\n".join(paragraphs)
            
            # Use a random seed in the prompt to further encourage variation
            seed = random.randint(10000, 99999)
            
            prompt = f"""You are an expert quiz generator. Based on the following document content about {topic},
generate exactly {num_questions} DIFFERENT challenging multiple choice questions, each with 4 options (A, B, C, D).

DOCUMENT CONTENT:
{shuffled_context}

INSTRUCTIONS:
1. Each question MUST be unique — cover different aspects, facts, or concepts from the document
2. Questions should require understanding, not just memorization
3. Each question must have 4 plausible options where only 1 is correct
4. Vary the position of the correct answer across questions (don't always put it at index 0)
5. Make options similar in length
6. Return ONLY a valid JSON array (no markdown, no extra text)
7. IMPORTANT: Do NOT use double quotes inside text values. Use single quotes instead if needed.
8. Random Seed for uniqueness: {seed} - ensure you do not repeat previous questions!

JSON FORMAT (REQUIRED) — return a JSON array of exactly {num_questions} objects:
[
  {{
    "question": "First question text here",
    "options": ["A) First option", "B) Second option", "C) Third option", "D) Fourth option"],
    "correct_answer": 0,
    "explanation": "Why the correct answer is correct."
  }},
  {{
    "question": "Second question text here (DIFFERENT from the first)",
    "options": ["A) First option", "B) Second option", "C) Third option", "D) Fourth option"],
    "correct_answer": 2,
    "explanation": "Why the correct answer is correct."
  }}
]

Replace the correct_answer values with the actual correct option index (0, 1, 2, or 3).
Generate exactly {num_questions} unique questions."""

            # Use a HIGHER temperature (0.8) specifically for quiz generation
            # The shared LLM uses 0.3 which is too deterministic — same prompt = same output
            quiz_llm = ChatOpenAI(
                base_url=self.llm.base_url,
                api_key=self.llm.api_key,
                model=self.llm.model_name,
                temperature=0.8
            )
            response = quiz_llm.invoke(prompt)

            response_text = response.content if hasattr(response, 'content') else str(response)

            import re
            try:
                quiz_list = json.loads(response_text)
            except json.JSONDecodeError:
                # Try to extract a JSON array from the response
                array_match = re.search(r'\[.*\]', response_text, re.DOTALL)
                if array_match:
                    try:
                        quiz_list = json.loads(array_match.group())
                    except json.JSONDecodeError as jde:
                        return {"success": False, "error": f"Failed to parse JSON array: {str(jde)}", "message": "Could not parse quiz questions"}
                else:
                    return {"success": False, "error": f"No JSON array found in response.", "message": "Could not parse quiz questions"}

            if not isinstance(quiz_list, list):
                return {"success": False, "error": "LLM did not return a list of questions", "message": "Unexpected response format"}

            questions = []
            for idx, quiz_data in enumerate(quiz_list):
                if not all(key in quiz_data for key in ["question", "options", "correct_answer"]):
                    continue  # skip malformed entries instead of failing entirely
                questions.append({
                    "question": quiz_data["question"],
                    "options": quiz_data["options"],
                    "correct_answer": quiz_data["correct_answer"],
                    "explanation": quiz_data.get("explanation", ""),
                    "quiz_id": f"quiz_{user_id}_{topic}_{hash(quiz_data['question']) % 10000}"
                })

            if not questions:
                return {"success": False, "error": "No valid questions parsed from LLM response", "message": "Could not generate quiz questions"}
            
            return {"success": True, "quiz": {"topic": topic, "questions": questions}, "user_id": user_id}
        
        except Exception as e:
            return {"success": False, "error": str(e), "message": "Error generating quiz questions"}
    
    def submit_answer(self, user_id: str, topic: str, question: str,
                     user_answer: int, correct_answer: int, explanation: str, options: list) -> dict:
        """
        Process submitted quiz answer deterministically
        
        Args:
            user_id: User ID
            topic: Quiz topic
            question: Question text
            user_answer: User's selected option (0-3)
            correct_answer: Correct option index (0-3)
            explanation: Pre-generated explanation string
            options: List of options
            
        Returns:
            Dictionary with evaluation result
        """
        try:
            is_correct = (user_answer == correct_answer)
            
            # Save result to progress database
            self.db.log_quiz_result(
                user_id=user_id,
                topic=topic,
                question=question,
                user_answer=user_answer,
                correct_answer=correct_answer,
                is_correct=is_correct
            )
            
            # If no explanation is provided, make a simple default one
            if not explanation:
                correct_text = options[correct_answer] if correct_answer < len(options) else ""
                if is_correct:
                    explanation = f"Correct! The correct answer is indeed '{correct_text}'."
                else:
                    explanation = f"Incorrect. The correct answer is '{correct_text}'."

            return {
                "success": True,
                "is_correct": is_correct,
                "feedback": explanation,
                "user_answer": user_answer,
                "correct_answer": correct_answer,
                "topic": topic,
                "user_id": user_id
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Error processing quiz answer"
            }
    
    def get_service_info(self) -> dict:
        """Get information about Quiz Service"""
        return {
            "name": "QuizService",
            "description": "Generate quiz questions from Knowledge Base",
            "capabilities": [
                "Generate multiple choice questions",
                "Evaluate user answers",
                "Provide feedback"
            ],
            "question_format": "Multiple choice (4 options)",
            "llm_model": "llama-2-7b-chat"
        }