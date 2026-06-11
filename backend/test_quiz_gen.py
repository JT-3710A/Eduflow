import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_notebook_services
import json

notebook_id = "6d8e10d3"
services = get_notebook_services(notebook_id)
if not services:
    print("Notebook not found!")
    sys.exit(1)

quiz_service = services['quiz_service']
result = quiz_service.generate_quiz(user_id="test_user", topic="embedded system", num_questions=7)
print("SUCCESS:", result.get("success"))
if result.get("success"):
    print(json.dumps(result["quiz"], indent=2))
else:
    print("ERROR:", result.get("error"))
    print("MESSAGE:", result.get("message"))
