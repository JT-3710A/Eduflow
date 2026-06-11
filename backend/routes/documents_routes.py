"""
DOCUMENTS ROUTES - documents_routes.py
========================================
PURPOSE: Handle document upload/status/reset for a specific notebook.
All endpoints require a notebook_id to scope the operation.

ENDPOINTS:
- POST /api/documents/upload  → Upload and index a document for a notebook
- GET  /api/documents/status  → Check KB status for a notebook
- POST /api/documents/reset   → Clear all documents for a notebook
"""

import os
import traceback
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

documents_bp = Blueprint('documents', __name__, url_prefix='/api/documents')

ALLOWED_EXTENSIONS = {'pdf', 'txt'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@documents_bp.route('/upload', methods=['POST'])
def upload_document():
    """
    Upload and index a document for a specific notebook.

    Request: multipart/form-data
        - file:        PDF or TXT file
        - notebook_id: Target notebook ID (required)

    Response:
        - success, message, filename, chunks_created
    """
    try:
        from models.notebook_manager import notebook_manager
        from app import get_notebook_services

        # --- Validate notebook_id ---
        notebook_id = request.form.get('notebook_id')
        if not notebook_id:
            return jsonify({"success": False, "message": "notebook_id is required"}), 400

        nb = notebook_manager.get_notebook(notebook_id)
        if not nb:
            return jsonify({"success": False, "message": f"Notebook '{notebook_id}' not found"}), 404

        # --- Validate file ---
        if 'file' not in request.files:
            return jsonify({"success": False, "message": "No file uploaded"}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({"success": False, "message": "No file selected"}), 400

        if not allowed_file(file.filename):
            return jsonify({"success": False, "message": "Unsupported file type. Upload PDF or TXT only."}), 400

        # --- Save file to this notebook's documents folder ---
        filename = secure_filename(file.filename)
        upload_folder = notebook_manager.get_documents_path(notebook_id)
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)

        # --- Add to this notebook's FAISS index ---
        services = get_notebook_services(notebook_id)
        result = services['knowledge_base'].add_documents(file_path)

        if result["success"]:
            notebook_manager.update_document_count(notebook_id, delta=1)
            return jsonify({
                "success": True,
                "message": f"Document '{filename}' uploaded and indexed successfully",
                "filename": filename,
                "chunks_created": result.get("chunks_created", 0)
            }), 200
        else:
            return jsonify({
                "success": False,
                "message": result.get("message", "Error indexing document")
            }), 500

    except Exception as e:
        return jsonify({
            "success": False,
            "message": "Error uploading document",
            "error": str(e),
            "trace": traceback.format_exc()
        }), 500


@documents_bp.route('/status', methods=['GET'])
def get_kb_status():
    """
    Get Knowledge Base status for a specific notebook.

    Request: ?notebook_id=<id>
    Response: { success, kb_status }
    """
    try:
        from models.notebook_manager import notebook_manager
        from app import get_notebook_services

        notebook_id = request.args.get('notebook_id')
        if not notebook_id:
            return jsonify({"success": False, "message": "notebook_id is required"}), 400

        nb = notebook_manager.get_notebook(notebook_id)
        if not nb:
            return jsonify({"success": False, "message": "Notebook not found"}), 404

        services = get_notebook_services(notebook_id)
        info = services['knowledge_base'].get_vectorstore_info()

        return jsonify({"success": True, "kb_status": info, "notebook": nb}), 200

    except Exception as e:
        return jsonify({"success": False, "message": f"Error getting KB status: {str(e)}"}), 500


@documents_bp.route('/reset', methods=['POST'])
def reset_knowledge_base():
    """
    Clear the FAISS index and all documents for a specific notebook.

    Request: { "notebook_id": "<id>" }
    Response: { success, message }
    """
    try:
        import shutil
        from models.notebook_manager import notebook_manager
        from app import _notebook_instances

        data = request.get_json() or {}
        notebook_id = data.get('notebook_id')
        if not notebook_id:
            return jsonify({"success": False, "message": "notebook_id is required"}), 400

        nb = notebook_manager.get_notebook(notebook_id)
        if not nb:
            return jsonify({"success": False, "message": "Notebook not found"}), 404

        # Delete FAISS index from disk
        faiss_path = notebook_manager.get_faiss_path(notebook_id)
        if os.path.exists(faiss_path):
            shutil.rmtree(faiss_path)
            os.makedirs(faiss_path, exist_ok=True)

        # Delete uploaded documents from disk
        docs_path = notebook_manager.get_documents_path(notebook_id)
        if os.path.exists(docs_path):
            shutil.rmtree(docs_path)
            os.makedirs(docs_path, exist_ok=True)

        # Evict the cached in-memory vectorstore so stale data is not served
        if notebook_id in _notebook_instances:
            _notebook_instances[notebook_id]['knowledge_base'].vectorstore = None
            _notebook_instances[notebook_id]['knowledge_base'].retriever = None

        # Reset document count
        notebook_manager.update_document_count(notebook_id, delta=-nb.get('document_count', 0))

        return jsonify({
            "success": True,
            "message": "Knowledge base cleared. You can now upload fresh documents."
        }), 200

    except Exception as e:
        return jsonify({"success": False, "message": f"Error resetting knowledge base: {str(e)}"}), 500