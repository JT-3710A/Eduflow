"""
CONFIG - config.py
===================
PURPOSE: All configuration settings in ONE place
USED BY: app.py (loads all settings from here)

WHY NEEDED:
- All settings in one place
- Easy to change (change once, updates everywhere)
- No hardcoded values scattered across files

SECTIONS:
- LM Studio settings
- Knowledge Base settings
- Database settings
- Flask settings
"""

import os

# Absolute base directory of the project (one level up from this config file)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))  # e.g., "E:\\Modified Eduflow"


class Config:
    """
    All EduFlow configuration settings
    Change settings here - updates entire project!
    """

    # ===================================================================
    # LM STUDIO SETTINGS
    # ===================================================================
    LM_STUDIO_BASE_URL  = os.getenv("LM_STUDIO_URL",   "http://10.10.7.175:1234/v1")
    LM_STUDIO_API_KEY   = os.getenv("LM_STUDIO_KEY",   "test-api")
    LM_STUDIO_MODEL     = os.getenv("LM_STUDIO_MODEL", "mistralai/mistral-7b-instruct-v0.3")
    LM_STUDIO_TEMP      = 0.3

    # ===================================================================
    # KNOWLEDGE BASE SETTINGS
    # ===================================================================
    FAISS_INDEX_PATH    = os.path.join(BASE_DIR, "faiss_index")  # absolute path for FAISS index
    EMBEDDING_MODEL     = "sentence-transformers/all-MiniLM-L6-v2"
    CHUNK_SIZE          = 700
    CHUNK_OVERLAP       = 100
    SEARCH_K_CHAT       = 3    # chunks for chat
    SEARCH_K_QUIZ       = 5    # chunks for quiz
    SEARCH_K_GAP        = 3    # chunks for gap

    # ===================================================================
    # DATABASE SETTINGS
    # ===================================================================
    DB_PATH             = "backend/data/progress_data.json"
    DOCUMENTS_PATH      = "backend/data/documents"

    # ===================================================================
    # GAP ANALYSIS SETTINGS
    # ===================================================================
    WEAK_TOPIC_THRESHOLD   = 60.0   # below 60% = weak
    STRONG_TOPIC_THRESHOLD = 80.0   # above 80% = strong

    # ===================================================================
    # FLASK SETTINGS
    # ===================================================================
    FLASK_HOST          = "0.0.0.0"
    FLASK_PORT          = 8000
    FLASK_DEBUG         = True
    CORS_ORIGINS        = "http://localhost:3000"


"""
HOW config.py WORKS
=====================

STEP 1: app.py IMPORTS CONFIG
--------------------------------
    from config import Config

    # Use settings:
    llm = LMStudioModel(
        base_url   = Config.LM_STUDIO_BASE_URL,
        api_key    = Config.LM_STUDIO_API_KEY,
        model_name = Config.LM_STUDIO_MODEL
    )

STEP 2: ALL SETTINGS IN ONE PLACE
------------------------------------
    If LM Studio URL changes:
    BEFORE: Update 3 different files
    AFTER:  Change ONLY config.py
            Config.LM_STUDIO_BASE_URL = "new_url"
            ✅ Updates everywhere!

STEP 3: ENVIRONMENT VARIABLES
--------------------------------
    os.getenv() checks .env file first:
    If .env has LM_STUDIO_URL → uses that
    If not → uses default value

    Example .env file:
    LM_STUDIO_URL=http://192.168.1.88:1234/v1
    LM_STUDIO_MODEL=llama-2-7b-chat

SETTINGS USED BY:
------------------
LM_STUDIO_*     → lm_studio_model.py
FAISS_*         → knowledge_base.py
EMBEDDING_*     → knowledge_base.py
DB_PATH         → progress_database.py
WEAK_TOPIC_*    → gap_service.py
FLASK_*         → app.py
"""