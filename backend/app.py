"""
APP - app.py
=============
PURPOSE: Main Flask application
         Multi-Notebook edition: each notebook has its own
         KnowledgeBase, ProgressDatabase, and Service instances
         cached in memory via `_notebook_instances` dict.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS

# Config
from config import Config

# Models
from models.knowledge_base import KnowledgeBase
from models.lm_studio_model import LMStudioModel
from models.progress_database import ProgressDatabase
from models.notebook_manager import notebook_manager

# Services
from services.chat_services import ChatService
from services.quiz_service import QuizService
from services.gap_service import GapService

# Routes
from routes.documents_routes import documents_bp
from routes.quiz_routes import quiz_bp
from routes.gap_routes import gap_bp
from routes.notebook_routes import notebook_bp


# ===================================================================
# STEP 1: CREATE FLASK APP
# ===================================================================

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB upload limit
CORS(app, origins=Config.CORS_ORIGINS)


# ===================================================================
# STEP 2: INITIALIZE SHARED LLM (reused across all notebooks)
# ===================================================================

llm = LMStudioModel(
    base_url=Config.LM_STUDIO_BASE_URL,
    api_key=Config.LM_STUDIO_API_KEY,
    model_name=Config.LM_STUDIO_MODEL,
    temperature=Config.LM_STUDIO_TEMP
)


# ===================================================================
# STEP 3: PER-NOTEBOOK INSTANCE CACHE
# ===================================================================

# Key: notebook_id (str)
# Value: dict with keys: knowledge_base, progress_database,
#                        chat_service, quiz_service, gap_service
_notebook_instances = {}


def get_notebook_services(notebook_id: str) -> dict | None:
    """
    Return (or lazily create) the set of service instances for a notebook.
    Returns None if the notebook_id doesn't exist.
    """
    if notebook_id not in _notebook_instances:
        nb = notebook_manager.get_notebook(notebook_id)
        if not nb:
            return None  # notebook not found

        # Create per-notebook KnowledgeBase pointing to this notebook's FAISS index
        kb = KnowledgeBase(
            index_path=notebook_manager.get_faiss_path(notebook_id),
            model_name=Config.EMBEDDING_MODEL
        )

        # Create per-notebook ProgressDatabase
        db = ProgressDatabase(
            db_path=notebook_manager.get_progress_path(notebook_id)
        )

        _notebook_instances[notebook_id] = {
            'knowledge_base': kb,
            'progress_database': db,
            'chat_service': ChatService(knowledge_base=kb, llm=llm),
            'quiz_service': QuizService(knowledge_base=kb, llm=llm, progress_database=db),
            'gap_service': GapService(knowledge_base=kb, llm=llm, progress_database=db),
        }
        print(f"[OK] Initialized services for notebook: {notebook_id}")

    return _notebook_instances[notebook_id]


# ===================================================================
# STEP 4: REGISTER ROUTES
# ===================================================================

app.register_blueprint(notebook_bp)
app.register_blueprint(documents_bp)
app.register_blueprint(quiz_bp)
app.register_blueprint(gap_bp)


# ===================================================================
# STEP 5: HEALTH CHECK
# ===================================================================

@app.route('/health', methods=['GET'])
def health_check():
    """Check if server is running."""
    return jsonify({
        "status": "running",
        "message": "EduFlow backend is running!",
        "port": Config.FLASK_PORT,
        "notebooks": len(notebook_manager.list_notebooks())
    }), 200


# ===================================================================
# STEP 6: CHAT ENDPOINT (per-notebook)
# ===================================================================

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Chat endpoint — scoped to a specific notebook.
    Request:  { notebook_id, message, user_id? }
    Response: { success, response }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "No data provided"}), 400

        notebook_id = data.get('notebook_id')
        message = data.get('message')
        user_id = data.get('user_id', 'default_user')

        if not notebook_id:
            return jsonify({"success": False, "message": "notebook_id is required"}), 400

        if not message:
            return jsonify({"success": False, "message": "message is required"}), 400

        services = get_notebook_services(notebook_id)
        if not services:
            return jsonify({"success": False, "message": f"Notebook '{notebook_id}' not found"}), 404

        result = services['chat_service'].chat(
            user_message=message,
            user_id=user_id
        )
        return jsonify(result), 200

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ===================================================================
# STEP 7: RUN SERVER
# ===================================================================

if __name__ == '__main__':
    print("EduFlow Backend Starting (Multi-Notebook Edition)...")
    print("=" * 60)

    # Test LLM connection
    print("\nTesting LM Studio connection...")
    llm_status = llm.test_connection()
    if llm_status["success"]:
        print(f"[OK] LM Studio connected: {llm_status['model']}")
    else:
        print(f"[WARN] LM Studio not connected: {llm_status['error']}")
        print(f"   Make sure LM Studio is running at {Config.LM_STUDIO_BASE_URL}")

    # Show notebook count
    notebooks = notebook_manager.list_notebooks()
    if len(notebooks) == 0:
        # Create a default notebook
        default_nb = notebook_manager.create_notebook('Default Notebook')
        # Optionally set its ID to 'default' for consistency
        default_nb['id'] = 'default'
        # Update the notebook list to reflect the custom ID
        # Remove the auto-generated entry and replace with custom ID
        notebook_manager.notebooks = [default_nb]
        notebook_manager._save()
        notebooks = [default_nb]
    print(f"\nNotebooks: {len(notebooks)} existing")

    print("\n" + "=" * 60)
    print(f"Server running at: http://localhost:{Config.FLASK_PORT}")
    print(f"Frontend URL:      http://localhost:3000")
    print("=" * 60 + "\n")

    app.run(
        host=Config.FLASK_HOST,
        port=Config.FLASK_PORT,
        debug=Config.FLASK_DEBUG
    )