"""
NOTEBOOK ROUTES - routes/notebook_routes.py
============================================
PURPOSE: CRUD endpoints for managing notebooks

ENDPOINTS:
- GET    /api/notebooks          → List all notebooks
- POST   /api/notebooks          → Create new notebook  { name }
- GET    /api/notebooks/<id>     → Get single notebook details
- DELETE /api/notebooks/<id>     → Delete notebook and all its data
"""

from flask import Blueprint, request, jsonify
from models.notebook_manager import notebook_manager

notebook_bp = Blueprint('notebooks', __name__, url_prefix='/api/notebooks')


@notebook_bp.route('', methods=['GET'])
def list_notebooks():
    """Return all notebooks."""
    try:
        notebooks = notebook_manager.list_notebooks()
        return jsonify({"success": True, "notebooks": notebooks}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@notebook_bp.route('', methods=['POST'])
def create_notebook():
    """
    Create a new notebook.
    Request: { "name": "Biology Chapter 5" }
    Response: { "success": true, "notebook": { id, name, created_at } }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "No data provided"}), 400

        name = data.get('name', '').strip()
        if not name:
            return jsonify({"success": False, "message": "Notebook name is required"}), 400

        notebook = notebook_manager.create_notebook(name)
        return jsonify({"success": True, "notebook": notebook}), 201

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@notebook_bp.route('/<notebook_id>', methods=['GET'])
def get_notebook(notebook_id):
    """Get details of a single notebook by ID."""
    try:
        nb = notebook_manager.get_notebook(notebook_id)
        if not nb:
            return jsonify({"success": False, "message": "Notebook not found"}), 404
        return jsonify({"success": True, "notebook": nb}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@notebook_bp.route('/<notebook_id>', methods=['DELETE'])
def delete_notebook(notebook_id):
    """
    Delete a notebook and ALL its data (FAISS index, documents, progress).
    Also evicts its cached service instances from memory.
    """
    try:
        # Evict from the in-memory service cache in app.py
        try:
            from app import _notebook_instances
            if notebook_id in _notebook_instances:
                del _notebook_instances[notebook_id]
        except Exception:
            pass

        notebook_manager.delete_notebook(notebook_id)
        return jsonify({"success": True, "message": "Notebook deleted successfully"}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
