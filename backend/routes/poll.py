# poll.py
from flask import Blueprint, jsonify
from ..database.models import AccidentCase, User

poll_bp = Blueprint('poll', __name__)

@poll_bp.route('/api/poll_latest_case')
def poll_latest_case():
    case = (
        AccidentCase.query
        .order_by(AccidentCase.id.desc())
        .first()
    )

    if case and case.user:
        return jsonify({
            "id": case.id,
            "user_id": case.user.id,
            "username": case.user.username,
            "created_at": case.created_at.isoformat()
        })
    else:
        return '', 204
