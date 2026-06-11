"""
EXCEPTIONS - exceptions.py
============================
PURPOSE: Custom exception classes for EduFlow
USED BY: All files across the project

EXCEPTIONS:
- EduFlowException      → Base exception for all errors
- KnowledgeBaseException → KB related errors
- LLMException          → LM Studio related errors
- DatabaseException     → Progress database errors
- QuizException         → Quiz generation errors
- GapAnalysisException  → Gap analysis errors
- DocumentException     → Document upload errors
- ConfigException       → Configuration errors
"""


# ===================================================================
# BASE EXCEPTION
# ===================================================================

class EduFlowException(Exception):
    """
    Base exception for EduFlow
    All other exceptions inherit from this
    """
    def __init__(self, message: str = "An error occurred in EduFlow"):
        self.message = message
        super().__init__(self.message)


# ===================================================================
# KNOWLEDGE BASE EXCEPTIONS
# ===================================================================

class KnowledgeBaseException(EduFlowException):
    """
    Raised when Knowledge Base operations fail
    Example: FAISS index not found, document loading error
    """
    def __init__(self, message: str = "Knowledge Base error"):
        super().__init__(message)


class DocumentNotFoundException(KnowledgeBaseException):
    """
    Raised when no documents are indexed yet
    Example: User tries to search before uploading documents
    """
    def __init__(self, message: str = "No documents indexed yet. Please upload documents first."):
        super().__init__(message)


class DocumentLoadException(KnowledgeBaseException):
    """
    Raised when document fails to load
    Example: Corrupted PDF, unsupported file type
    """
    def __init__(self, message: str = "Failed to load document"):
        super().__init__(message)


# ===================================================================
# LLM EXCEPTIONS
# ===================================================================

class LLMException(EduFlowException):
    """
    Raised when LM Studio operations fail
    Example: LM Studio not running, connection refused
    """
    def __init__(self, message: str = "LLM error occurred"):
        super().__init__(message)


class LLMConnectionException(LLMException):
    """
    Raised when cannot connect to LM Studio
    Example: LM Studio server is not running
    """
    def __init__(self, message: str = "Cannot connect to LM Studio. Please make sure it is running."):
        super().__init__(message)


class LLMResponseException(LLMException):
    """
    Raised when LLM returns invalid response
    Example: Empty response, invalid JSON format
    """
    def __init__(self, message: str = "Invalid response from LLM"):
        super().__init__(message)


# ===================================================================
# DATABASE EXCEPTIONS
# ===================================================================

class DatabaseException(EduFlowException):
    """
    Raised when Progress Database operations fail
    Example: Cannot read/write JSON file
    """
    def __init__(self, message: str = "Database error occurred"):
        super().__init__(message)


class DatabaseSaveException(DatabaseException):
    """
    Raised when saving to database fails
    Example: File permission error
    """
    def __init__(self, message: str = "Failed to save to database"):
        super().__init__(message)


class DatabaseLoadException(DatabaseException):
    """
    Raised when loading from database fails
    Example: Corrupted JSON file
    """
    def __init__(self, message: str = "Failed to load from database"):
        super().__init__(message)


# ===================================================================
# QUIZ EXCEPTIONS
# ===================================================================

class QuizException(EduFlowException):
    """
    Raised when Quiz operations fail
    Example: Cannot generate question, invalid answer
    """
    def __init__(self, message: str = "Quiz error occurred"):
        super().__init__(message)


class QuizGenerationException(QuizException):
    """
    Raised when quiz question generation fails
    Example: LLM returns invalid format
    """
    def __init__(self, message: str = "Failed to generate quiz question"):
        super().__init__(message)


class QuizAnswerException(QuizException):
    """
    Raised when quiz answer submission fails
    Example: Invalid answer index
    """
    def __init__(self, message: str = "Failed to process quiz answer"):
        super().__init__(message)


# ===================================================================
# GAP ANALYSIS EXCEPTIONS
# ===================================================================

class GapAnalysisException(EduFlowException):
    """
    Raised when Gap Analysis operations fail
    Example: No quiz results to analyze
    """
    def __init__(self, message: str = "Gap analysis error occurred"):
        super().__init__(message)


# ===================================================================
# DOCUMENT EXCEPTIONS
# ===================================================================

class DocumentException(EduFlowException):
    """
    Raised when Document operations fail
    Example: Unsupported file type, file too large
    """
    def __init__(self, message: str = "Document error occurred"):
        super().__init__(message)


class UnsupportedFileTypeException(DocumentException):
    """
    Raised when unsupported file type is uploaded
    Example: User uploads .xlsx or .docx
    """
    def __init__(self, message: str = "Unsupported file type. Please upload PDF or TXT files only."):
        super().__init__(message)


# ===================================================================
# CONFIG EXCEPTIONS
# ===================================================================

class ConfigException(EduFlowException):
    """
    Raised when Configuration errors occur
    Example: Missing environment variables
    """
    def __init__(self, message: str = "Configuration error occurred"):
        super().__init__(message)


"""
HOW exceptions.py WORKS
=========================

STEP 1: HIERARCHY
------------------
EduFlowException (BASE)
    ↓
    ├── KnowledgeBaseException
    │       ├── DocumentNotFoundException
    │       └── DocumentLoadException
    │
    ├── LLMException
    │       ├── LLMConnectionException
    │       └── LLMResponseException
    │
    ├── DatabaseException
    │       ├── DatabaseSaveException
    │       └── DatabaseLoadException
    │
    ├── QuizException
    │       ├── QuizGenerationException
    │       └── QuizAnswerException
    │
    ├── GapAnalysisException
    ├── DocumentException
    │       └── UnsupportedFileTypeException
    └── ConfigException


STEP 2: HOW SERVICES USE EXCEPTIONS
-------------------------------------
    # In knowledge_base.py
    from models.exceptions import DocumentNotFoundException

    def search(self, query):
        if self.vectorstore is None:
            raise DocumentNotFoundException()


    # In lm_studio_model.py
    from models.exceptions import LLMConnectionException

    def invoke(self, prompt):
        try:
            response = self.llm.invoke(prompt)
        except Exception as e:
            raise LLMConnectionException(str(e))


    # In quiz_service.py
    from models.exceptions import QuizGenerationException

    def generate_quiz(self, topic):
        try:
            quiz = self.llm.invoke_json(prompt)
        except Exception as e:
            raise QuizGenerationException(str(e))


STEP 3: HOW ROUTES CATCH EXCEPTIONS
--------------------------------------
    # In quiz_routes.py
    from models.exceptions import QuizException

    @app.route('/api/quiz/generate')
    def generate_quiz():
        try:
            quiz = quiz_service.generate_quiz(topic)
            return jsonify(quiz)
        except QuizException as e:
            return jsonify({"error": e.message}), 400
        except EduFlowException as e:
            return jsonify({"error": e.message}), 500


SIMPLE FLOW:
-------------
Service raises exception
        ↓
Route catches exception
        ↓
Returns error message to frontend
        ↓
Frontend shows error to user
"""