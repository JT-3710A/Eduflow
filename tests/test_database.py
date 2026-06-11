import pytest
import json
import os
from unittest.mock import patch

def test_progress_database_load_save(tmp_path):
    db_path = str(tmp_path / "progress_data.json")
    with patch("backend.models.progress_database.DB_PATH", db_path):
        from importlib import reload
        import backend.models.progress_database as mod
        reload(mod)
        db = mod.ProgressDatabase()
        db.save({"user1": {"quiz_results": [], "progress": {}}})
        data = db.load()
        assert "user1" in data

def test_get_user_default(tmp_path):
    db_path = str(tmp_path / "progress_data.json")
    with open(db_path, "w") as f:
        json.dump({}, f)
    with patch("backend.models.progress_database.DB_PATH", db_path):
        from importlib import reload
        import backend.models.progress_database as mod
        reload(mod)
        db = mod.ProgressDatabase()
        result = db.get_user("nonexistent")
        assert result == {"quiz_results": [], "progress": {}}
