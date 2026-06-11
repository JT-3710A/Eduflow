"""
Notebook Manager - models/notebook_manager.py
Manages notebook metadata: id, name, created_at
Stores metadata in: e:\\Modified Eduflow\\notebooks\\notebooks.json
Each notebook's data lives in: notebooks/<notebook_id>/
"""
import json
import os
import uuid
from pathlib import Path
from datetime import datetime

# Absolute path to the notebooks directory (root of project)
NOTEBOOKS_BASE_DIR = os.path.join(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")),
    "notebooks"
)
NOTEBOOKS_JSON = os.path.join(NOTEBOOKS_BASE_DIR, "notebooks.json")


class NotebookManager:
    """
    Manages creation, listing, and deletion of notebooks.
    Each notebook has its own isolated:
      - FAISS index       → notebooks/<id>/faiss_index/
      - Uploaded files    → notebooks/<id>/documents/
      - Progress/quiz DB  → notebooks/<id>/progress.json
    """

    def __init__(self):
        Path(NOTEBOOKS_BASE_DIR).mkdir(parents=True, exist_ok=True)
        self._load()

    def _load(self):
        """Load notebook list from disk."""
        if os.path.exists(NOTEBOOKS_JSON):
            with open(NOTEBOOKS_JSON, 'r', encoding='utf-8') as f:
                self.notebooks = json.load(f)
        else:
            self.notebooks = []
            self._save()

    def _save(self):
        """Persist notebook list to disk."""
        with open(NOTEBOOKS_JSON, 'w', encoding='utf-8') as f:
            json.dump(self.notebooks, f, indent=2, ensure_ascii=False)

    # ---------------------------------------------------------------
    # Path helpers
    # ---------------------------------------------------------------

    def get_notebook_dir(self, notebook_id: str) -> str:
        return os.path.join(NOTEBOOKS_BASE_DIR, notebook_id)

    def get_faiss_path(self, notebook_id: str) -> str:
        return os.path.join(NOTEBOOKS_BASE_DIR, notebook_id, "faiss_index")

    def get_documents_path(self, notebook_id: str) -> str:
        return os.path.join(NOTEBOOKS_BASE_DIR, notebook_id, "documents")

    def get_progress_path(self, notebook_id: str) -> str:
        return os.path.join(NOTEBOOKS_BASE_DIR, notebook_id, "progress.json")

    # ---------------------------------------------------------------
    # CRUD
    # ---------------------------------------------------------------

    def list_notebooks(self) -> list:
        """Return all notebooks."""
        return self.notebooks

    def get_notebook(self, notebook_id: str) -> dict | None:
        """Return a single notebook by id, or None."""
        return next((n for n in self.notebooks if n['id'] == notebook_id), None)

    def create_notebook(self, name: str) -> dict:
        """
        Create a new notebook with a unique ID.
        Creates the necessary subdirectories on disk.
        Returns the new notebook dict.
        """
        notebook_id = str(uuid.uuid4())[:8]
        notebook = {
            'id': notebook_id,
            'name': name,
            'created_at': datetime.now().isoformat(),
            'document_count': 0,
        }
        # Create subdirectories for this notebook
        Path(self.get_faiss_path(notebook_id)).mkdir(parents=True, exist_ok=True)
        Path(self.get_documents_path(notebook_id)).mkdir(parents=True, exist_ok=True)

        self.notebooks.append(notebook)
        self._save()
        print(f"[OK] Created notebook: '{name}' (id={notebook_id})")
        return notebook

    def delete_notebook(self, notebook_id: str) -> bool:
        """
        Delete a notebook and all its data (FAISS index, documents, progress).
        Returns True on success.
        """
        import shutil
        nb_dir = self.get_notebook_dir(notebook_id)
        if os.path.exists(nb_dir):
            shutil.rmtree(nb_dir)
        self.notebooks = [n for n in self.notebooks if n['id'] != notebook_id]
        self._save()
        print(f"[OK] Deleted notebook id={notebook_id}")
        return True

    def update_document_count(self, notebook_id: str, delta: int = 1):
        """Increment or decrement the document count for a notebook."""
        for nb in self.notebooks:
            if nb['id'] == notebook_id:
                nb['document_count'] = nb.get('document_count', 0) + delta
                break
        self._save()


# Singleton instance — import this everywhere
notebook_manager = NotebookManager()
