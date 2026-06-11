"""
GAP ROUTES - gap_routes.py
============================
PURPOSE: Handle gap analysis API endpoints scoped to a specific notebook.

ENDPOINTS:
- GET /api/gap/analysis     → Get weak topics + suggestions  ?notebook_id=<id>
- GET /api/gap/performance  → Get overall performance stats  ?notebook_id=<id>
"""

from flask import Blueprint, request, jsonify

gap_bp = Blueprint('gap', __name__, url_prefix='/api/gap')


@gap_bp.route('/analysis', methods=['GET'])
def get_gap_analysis():
    """
    Get gap analysis (weak topics + suggestions) for a specific notebook.

    Request: ?notebook_id=<id>&user_id=<user>&threshold=60.0
    Response: { success, has_gaps, weak_topic_count, analysis }
    """
    try:
        from app import get_notebook_services

        notebook_id = request.args.get('notebook_id')
        user_id = request.args.get('user_id', 'default_user')
        threshold = float(request.args.get('threshold', 60.0))

        if not notebook_id:
            return jsonify({"success": False, "message": "notebook_id is required"}), 400

        services = get_notebook_services(notebook_id)
        if not services:
            return jsonify({"success": False, "message": "Notebook not found"}), 404

        result = services['gap_service'].get_gap_analysis(
            user_id=user_id,
            threshold=threshold
        )

        if result["success"]:
            return jsonify({
                "success": True,
                "has_gaps": result.get("has_gaps", False),
                "message": result.get("message", ""),
                "weak_topic_count": result.get("weak_topic_count", 0),
                "analysis": result.get("analysis", [])
            }), 200
        else:
            return jsonify({"success": False, "message": result.get("error", "Error getting gap analysis")}), 500

    except Exception as e:
        return jsonify({"success": False, "message": f"Error getting gap analysis: {str(e)}"}), 500


@gap_bp.route('/performance', methods=['GET'])
def get_performance():
    """
    Get overall performance summary for a specific notebook.

    Request: ?notebook_id=<id>&user_id=<user>
    Response: { success, summary }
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

        result = services['gap_service'].get_performance_summary(user_id)

        if result["success"]:
            if result["summary"]["total_quizzes"] == 0:
                result["summary"]["message"] = "No quiz results yet. Take some quizzes first!"
            return jsonify(result), 200
        else:
            return jsonify({"success": False, "message": result.get("error", "Error getting performance")}), 500

    except Exception as e:
        return jsonify({"success": False, "message": f"Error getting performance: {str(e)}"}), 500