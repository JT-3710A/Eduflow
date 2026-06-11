"""
QUIZ ROUTES - quiz_routes.py
==============================
PURPOSE: Handle quiz API endpoints scoped to a specific notebook.

ENDPOINTS:
- POST /api/quiz/generate  → Generate quiz question  { notebook_id, topic }
- POST /api/quiz/submit    → Submit quiz answer       { notebook_id, topic, question, options, user_answer }
- GET  /api/quiz/history   → Get quiz history         ?notebook_id=<id>
"""

from flask import Blueprint, request, jsonify

quiz_bp = Blueprint('quiz', __name__, url_prefix='/api/quiz')


@quiz_bp.route('/generate', methods=['POST'])
def generate_quiz():
    """
    Generate a quiz consisting of *num_questions* multiple‑choice questions on a specific topic.

    Request: { notebook_id, topic, user_id?, num_questions? }
    Response: { success, quiz: { topic, questions: [...] } }
    """
    try:
        from app import get_notebook_services

        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "No data provided"}), 400

        notebook_id = data.get('notebook_id')
        topic = data.get('topic')
        user_id = data.get('user_id', 'default_user')
        num_questions = data.get('num_questions', 7)

        if not notebook_id:
            return jsonify({"success": False, "message": "notebook_id is required"}), 400
        if not topic:
            return jsonify({"success": False, "message": "topic is required"}), 400

        services = get_notebook_services(notebook_id)
        if not services:
            return jsonify({"success": False, "message": f"Notebook '{notebook_id}' not found"}), 404

        result = services['quiz_service'].generate_quiz(user_id=user_id, topic=topic, num_questions=num_questions)

        if result["success"]:
            return jsonify({"success": True, "quiz": result["quiz"]}), 200
        else:
            return jsonify({"success": False, "message": result.get("error", "Error generating quiz")}), 500

    except Exception as e:
        return jsonify({"success": False, "message": f"Error generating quiz: {str(e)}"}), 500


@quiz_bp.route('/submit', methods=['POST'])
def submit_answer():
    """
    Submit a quiz answer for a specific notebook.

    Request: { notebook_id, user_id?, topic, question, options, user_answer }
    Response: { success, is_correct, feedback, correct_answer }
    """
    try:
        from app import get_notebook_services

        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "No data provided"}), 400

        notebook_id = data.get('notebook_id')
        user_id = data.get('user_id', 'default_user')
        topic = data.get('topic')
        question = data.get('question')
        options = data.get('options')
        user_answer = data.get('user_answer')
        correct_answer = data.get('correct_answer')
        explanation = data.get('explanation', '')

        if not notebook_id:
            return jsonify({"success": False, "message": "notebook_id is required"}), 400

        if not all([topic, question, options, user_answer is not None, correct_answer is not None]):
            return jsonify({"success": False, "message": "topic, question, options, user_answer, correct_answer are required"}), 400

        if not isinstance(options, list) or len(options) != 4:
            return jsonify({"success": False, "message": "options must be a list of 4 choices"}), 400

        services = get_notebook_services(notebook_id)
        if not services:
            return jsonify({"success": False, "message": f"Notebook '{notebook_id}' not found"}), 404

        result = services['quiz_service'].submit_answer(
            user_id=user_id,
            topic=topic,
            question=question,
            user_answer=user_answer,
            correct_answer=correct_answer,
            explanation=explanation,
            options=options
        )

        if result["success"]:
            return jsonify({
                "success": True,
                "is_correct": result["is_correct"],
                "feedback": result["feedback"],
                "correct_answer": result.get("correct_answer")
            }), 200
        else:
            return jsonify({"success": False, "message": result.get("error", "Error submitting answer")}), 500

    except Exception as e:
        return jsonify({"success": False, "message": f"Error submitting answer: {str(e)}"}), 500


@quiz_bp.route('/history', methods=['GET'])
def get_quiz_history():
    """
    Get quiz history for a specific notebook.

    Request: ?notebook_id=<id>&user_id=<user>
    Response: { success, total_quizzes, history }
    """
    try:
        from app import get_notebook_services

        notebook_id = request.args.get('notebook_id')
        user_id = request.args.get('user_id', 'default_user')

        if not notebook_id:
            return jsonify({"success": False, "message": "notebook_id is required"}), 400

        services = get_notebook_services(notebook_id)
        if not services:
            return jsonify({"success": False, "message": "Notebook not found"}), 404

        results = services['progress_database'].get_all_results(user_id)
        return jsonify({
            "success": True,
            "user_id": user_id,
            "total_quizzes": len(results),
            "history": results
        }), 200

    except Exception as e:
        return jsonify({"success": False, "message": f"Error getting quiz history: {str(e)}"}), 500