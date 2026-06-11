"""
Progress Database for EduFlow
Handles ONLY storage and retrieval of quiz results
NO analysis, NO weak topic finding - that belongs in gap_service.py
"""

import json
import os
from pathlib import Path
from datetime import datetime


class ProgressDatabase:
    """
    Progress Database - ONLY saves and retrieves quiz results
    Stores data in JSON file for persistence
    """

    def __init__(self, db_path: str = "backend/data/progress_data.json"):
        """
        Initialize Progress Database

        Args:
            db_path: Path to JSON database file
        """
        self.db_path = db_path
        self.data = {
            "quiz_results": []
        }

        # Create directories if they don't exist
        Path(os.path.dirname(db_path)).mkdir(parents=True, exist_ok=True)

        # Load existing data if file exists
        self._load_database()

    # ===================================================================
    # PRIVATE METHODS - Internal file operations
    # ===================================================================

    def _load_database(self):
        """Load existing database from JSON file"""
        try:
            if os.path.exists(self.db_path):
                with open(self.db_path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                if not isinstance(self.data, dict):
                    self.data = {"quiz_results": []}
                elif "quiz_results" not in self.data:
                    self.data["quiz_results"] = []
                print(f"[OK] Loaded progress database from {self.db_path}")
            else:
                print(f"[INFO] New progress database will be created at {self.db_path}")
                self._save_database()
        except Exception as e:
            print(f"Error loading database: {str(e)}")
            self.data = {"quiz_results": []}

    def _save_database(self):
        """Save database to JSON file"""
        try:
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving database: {str(e)}")

    # ===================================================================
    # PUBLIC METHODS - Storage and Retrieval ONLY
    # ===================================================================

    def log_quiz_result(self, user_id: str, topic: str, question: str,
                        user_answer: int, correct_answer: int,
                        is_correct: bool) -> dict:
        """
        Save a quiz result to database

        Args:
            user_id: User ID
            topic: Quiz topic (e.g. "photosynthesis")
            question: Question text
            user_answer: User's selected answer index (0-3)
            correct_answer: Correct answer index (0-3)
            is_correct: Whether answer was correct

        Returns:
            Success/error message
        """
        try:
            # Create result record
            result = {
                "id": len(self.data["quiz_results"]) + 1,
                "user_id": user_id,
                "topic": topic,
                "question": question,
                "user_answer": user_answer,
                "correct_answer": correct_answer,
                "is_correct": is_correct,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

            # Add to list
            self.data["quiz_results"].append(result)

            # Save to disk immediately
            self._save_database()

            return {
                "success": True,
                "message": "Quiz result saved successfully",
                "result_id": result["id"]
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Error saving quiz result"
            }

    def get_all_results(self, user_id: str) -> list:
        """
        Get ALL quiz results for a specific user

        Args:
            user_id: User ID

        Returns:
            List of all quiz results for this user
        """
        try:
            user_results = [
                r for r in self.data["quiz_results"]
                if r["user_id"] == user_id
            ]
            return user_results

        except Exception as e:
            print(f"Error getting results: {str(e)}")
            return []

    def get_topic_accuracy(self, user_id: str, topic: str) -> float:
        """
        Get accuracy percentage for a specific topic

        Args:
            user_id: User ID
            topic: Topic name

        Returns:
            Accuracy percentage (0.0 - 100.0)
        """
        try:
            # Get results for this topic
            topic_results = self.get_results_by_topic(user_id, topic)

            if not topic_results:
                return 0.0

            # Calculate accuracy
            correct = sum(1 for r in topic_results if r["is_correct"])
            total = len(topic_results)
            accuracy = (correct / total) * 100

            return round(accuracy, 1)

        except Exception as e:
            print(f"Error getting topic accuracy: {str(e)}")
            return 0.0

    def get_results_by_topic(self, user_id: str, topic: str) -> list:
        """
        Get all results for a specific topic

        Args:
            user_id: User ID
            topic: Topic name

        Returns:
            List of results for this topic
        """
        try:
            all_results = self.get_all_results(user_id)
            topic_results = [r for r in all_results if r["topic"] == topic]
            return topic_results

        except Exception as e:
            print(f"Error getting results by topic: {str(e)}")
            return []

    def get_recent_results(self, user_id: str, limit: int = 10) -> list:
        """
        Get most recent quiz results for a user

        Args:
            user_id: User ID
            limit: Number of recent results to return (default: 10)

        Returns:
            List of recent quiz results
        """
        try:
            user_results = self.get_all_results(user_id)

            # Return last N results
            return user_results[-limit:] if user_results else []

        except Exception as e:
            print(f"Error getting recent results: {str(e)}")
            return []

    def get_database_info(self) -> dict:
        """
        Get basic information about the database

        Returns:
            Dictionary with database status and info
        """
        try:
            return {
                "status": "Active",
                "db_path": self.db_path,
                "total_results": len(self.data["quiz_results"]),
                "file_exists": os.path.exists(self.db_path)
            }
        except Exception as e:
            return {
                "status": "Error",
                "error": str(e)
            }





            """
PROGRESS DATABASE - progress_database.py
=========================================
PURPOSE: Save and retrieve quiz results ONLY
STORAGE: backend/data/progress_data.json
USED BY: quiz_service.py (save), gap_service.py (read)

METHODS:
- __init__()              → Set file path, load existing data
- _load_database()        → Load JSON file on app start
- _save_database()        → Save data to disk after every change

- log_quiz_result()       → Save quiz answer to JSON file
                            Called by: quiz_service.py
                            Saves: user_id, topic, question,
                                   user_answer, correct_answer,
                                   is_correct, timestamp

- get_all_results()       → Return ALL results for a user
                            Called by: gap_service.py

- get_topic_accuracy()    → Return accuracy % for one topic
                            Example: photosynthesis = 50%

- get_results_by_topic()  → Return results filtered by topic
                            Example: all photosynthesis results

- get_recent_results()    → Return last N results (default: 10)

- get_database_info()     → Return DB status and total results

DATA STORED PER QUIZ:
{
    id, user_id, topic, question,
    user_answer, correct_answer,
    is_correct, timestamp
}
"""