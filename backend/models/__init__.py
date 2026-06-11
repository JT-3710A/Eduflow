
"""
__init__.py
============
PURPOSE: Makes this folder a Python package
CONTAINS: Nothing (empty file)

WHY NEEDED:
Without this file:
    from models.knowledge_base import KnowledgeBase
    ❌ ERROR: models is not recognized

With this file:
    from models.knowledge_base import KnowledgeBase
    ✅ WORKS: models is recognized as package

LOCATIONS:
    backend/models/__init__.py   → makes models a package
    backend/services/__init__.py → makes services a package
    backend/routes/__init__.py   → makes routes a package
    backend/utils/__init__.py    → makes utils a package
"""