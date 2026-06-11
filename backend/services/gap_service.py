"""
Gap Service for EduFlow
Analyzes quiz results to identify weak topics and generate learning suggestions
"""

class GapService:
    """
    Gap Service - Analyze learning gaps and provide suggestions
    Identifies weak topics and generates personalized recommendations
    """
    
    def __init__(self, knowledge_base, llm, progress_database):
        """
        Initialize Gap Service
        
        Args:
            knowledge_base: KnowledgeBase instance
            llm: Pre-configured LLM instance (created in app.py)
            progress_database: ProgressDatabase instance
        """
        self.kb = knowledge_base
        self.llm = llm
        self.db = progress_database
    
    def get_gap_analysis(self, user_id: str, threshold: float = 60.0) -> dict:
        """
        Analyze learning gaps and generate suggestions
        
        Args:
            user_id: User ID
            threshold: Accuracy threshold for weak topics (default: 60%)
            
        Returns:
            Dictionary with gap analysis and suggestions
        """
        try:
            # Step 1: Get all quiz results for user
            all_results = self.db.get_all_results(user_id)
            
            if not all_results:
                return {
                    "success": True,
                    "has_gaps": False,
                    "message": "No quiz results yet. Take some quizzes to identify weak areas!",
                    "analysis": []
                }
            
            # Step 2: Calculate accuracy per topic
            topic_stats = {}
            for result in all_results:
                topic = result.get("topic", "Unknown")
                if topic not in topic_stats:
                    topic_stats[topic] = {"correct": 0, "total": 0}
                
                topic_stats[topic]["total"] += 1
                if result.get("is_correct"):
                    topic_stats[topic]["correct"] += 1
            
            # Step 3: Find weak topics
            weak_topics = []
            for topic, stats in topic_stats.items():
                accuracy = (stats["correct"] / stats["total"]) * 100 if stats["total"] > 0 else 0
                
                if accuracy < threshold:
                    weak_topics.append({
                        "topic": topic,
                        "accuracy": accuracy,
                        "correct": stats["correct"],
                        "total": stats["total"]
                    })
            
            # If no weak topics
            if not weak_topics:
                return {
                    "success": True,
                    "has_gaps": False,
                    "message": "🎉 Great job! No significant knowledge gaps identified. Keep practicing!",
                    "analysis": []
                }
            
            # Step 4: For each weak topic, generate suggestion
            analysis = []
            for topic_data in weak_topics:
                topic = topic_data["topic"]
                accuracy = topic_data["accuracy"]
                
                # Get context from KB for this topic
                context = self.kb.search(topic, k=3)
                
                # Generate suggestion
                suggestion = self._generate_suggestion(topic, accuracy, context)
                
                analysis.append({
                    "topic": topic,
                    "accuracy": round(accuracy, 1),
                    "attempts": topic_data["total"],
                    "correct": topic_data["correct"],
                    "status": "weak",
                    "suggestion": suggestion,
                    "recommendation": f"Review the material above and retake the quiz on {topic}"
                })
            
            # Sort by accuracy (weakest first)
            analysis.sort(key=lambda x: x["accuracy"])
            
            return {
                "success": True,
                "has_gaps": True,
                "weak_topic_count": len(analysis),
                "message": f"Found {len(analysis)} weak area(s). Review suggestions to improve.",
                "analysis": analysis,
                "user_id": user_id
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Error analyzing gaps"
            }
    
    def _generate_suggestion(self, topic: str, accuracy: float, context: str) -> str:
        """
        Generate personalized learning suggestion using LLM
        
        Args:
            topic: Topic name
            accuracy: Current accuracy percentage
            context: Knowledge base content
            
        Returns:
            Personalized suggestion text
        """
        try:
            prompt = f"""You are a helpful study assistant. A student is struggling with "{topic}" 
and scored {accuracy}% on quiz attempts about this topic.

Here is relevant study material about {topic}:
{context}

Generate a SHORT, encouraging, and ACTIONABLE suggestion (2-3 sentences max) to help them improve.

Focus on:
1. THE KEY CONCEPT they need to understand
2. ONE SPECIFIC TIP or strategy to help them

Be concise, supportive, and practical."""
            
            response = self.llm.invoke(prompt)
            suggestion = response.content if hasattr(response, 'content') else str(response)
            
            return suggestion.strip()
        
        except Exception as e:
            # Fallback suggestion if LLM fails
            return f"Review the material above carefully and focus on understanding the key concepts. Try the quiz again after studying."
    
    def get_performance_summary(self, user_id: str) -> dict:
        """
        Get overall performance summary
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary with performance statistics
        """
        try:
            all_results = self.db.get_all_results(user_id)
            
            if not all_results:
                return {
                    "success": True,
                    "summary": {
                        "total_quizzes": 0,
                        "overall_accuracy": 0,
                        "topics_covered": 0,
                        "strong_topics": [],
                        "weak_topics": []
                    }
                }
            
            # Calculate overall accuracy
            total_quizzes = len(all_results)
            correct_answers = sum(1 for r in all_results if r.get("is_correct"))
            overall_accuracy = (correct_answers / total_quizzes * 100) if total_quizzes > 0 else 0
            
            # Count unique topics
            topics = set(r.get("topic") for r in all_results if r.get("topic"))
            
            return {
                "success": True,
                "summary": {
                    "total_quizzes": total_quizzes,
                    "overall_accuracy": round(overall_accuracy, 1),
                    "correct_answers": correct_answers,
                    "topics_covered": len(topics),
                    "strong_topics": self._get_strong_topics(all_results, threshold=80.0),
                    "weak_topics": self._get_weak_topics(all_results, threshold=60.0)
                },
                "user_id": user_id
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Error getting performance summary"
            }
    
    def get_weak_topics(self, user_id: str, threshold: float = 60.0) -> list:
        """Get topics where user is struggling (public API)"""
        results = self.db.get_all_results(user_id)
        return self._get_weak_topics(results, threshold)

    def get_strong_topics(self, user_id: str, threshold: float = 80.0) -> list:
        """Get topics where user is performing well (public API)"""
        results = self.db.get_all_results(user_id)
        return self._get_strong_topics(results, threshold)

    def _get_strong_topics(self, results: list, threshold: float = 80.0) -> list:
        """Get topics where user is performing well"""
        topic_stats = {}
        for result in results:
            topic = result.get("topic", "Unknown")
            if topic not in topic_stats:
                topic_stats[topic] = {"correct": 0, "total": 0}
            topic_stats[topic]["total"] += 1
            if result.get("is_correct"):
                topic_stats[topic]["correct"] += 1
        
        strong_topics = []
        for topic, stats in topic_stats.items():
            accuracy = (stats["correct"] / stats["total"]) * 100 if stats["total"] > 0 else 0
            if accuracy >= threshold:
                strong_topics.append({
                    "topic": topic,
                    "accuracy": round(accuracy, 1)
                })
        
        return sorted(strong_topics, key=lambda x: x["accuracy"], reverse=True)
    
    def _get_weak_topics(self, results: list, threshold: float = 60.0) -> list:
        """Get topics where user is struggling"""
        topic_stats = {}
        for result in results:
            topic = result.get("topic", "Unknown")
            if topic not in topic_stats:
                topic_stats[topic] = {"correct": 0, "total": 0}
            topic_stats[topic]["total"] += 1
            if result.get("is_correct"):
                topic_stats[topic]["correct"] += 1
        
        weak_topics = []
        for topic, stats in topic_stats.items():
            accuracy = (stats["correct"] / stats["total"]) * 100 if stats["total"] > 0 else 0
            if accuracy < threshold:
                weak_topics.append({
                    "topic": topic,
                    "accuracy": round(accuracy, 1)
                })
        
        return sorted(weak_topics, key=lambda x: x["accuracy"])
    
    def get_service_info(self) -> dict:
        """Get information about Gap Service"""
        return {
            "name": "GapService",
            "description": "Analyze learning gaps and provide suggestions",
            "capabilities": [
                "Identify weak topics",
                "Generate personalized suggestions",
                "Track performance summary",
                "Show strong and weak areas"
            ],
            "weak_topic_threshold": "60% accuracy",
            "strong_topic_threshold": "80% accuracy",
            "llm_model": "llama-2-7b-chat"
        }