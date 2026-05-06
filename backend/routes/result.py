import os
from flask import Blueprint, render_template, jsonify, request
from ..database.models import AccidentCase
from .accident_similarity_faiss import get_similar_cases


result_bp = Blueprint('result', __name__)

@result_bp.route('/result/<int:case_id>', methods=['GET'])
def view_result(case_id):
    case = AccidentCase.query.get(case_id)
    if not case:
        return jsonify({'error': 'Case not found'}), 404

    def rel_path(path):
        if path:
            return path.replace("\\", "/").split("static/", 1)[-1]
        return None

    image_relative = rel_path(case.image_path) if case.image_path else None
    video_relative = rel_path(case.video_path) if case.video_path else None

    # Get similar cases based on embedding
    similar_cases = get_similar_cases(case_id, k=3) if case.embedding else []

    # ✅ NEW: Find other users who uploaded the same image (same hash)
    same_image_cases = []
    if case.image_hash:
        same_image_cases = AccidentCase.query.filter(
            AccidentCase.image_hash == case.image_hash,
            AccidentCase.id != case.id
        ).all()

    return render_template(
        'result.html',
        case=case,
        image_path=image_relative,
        video_path=video_relative,
        similar_cases=similar_cases,
        same_image_cases=same_image_cases  # Pass to template
    )


@result_bp.route('/result-json/<int:case_id>', methods=['GET'])
def view_result_json(case_id):
    case = AccidentCase.query.get(case_id)
    if not case:
        return jsonify({'error': 'Case not found'}), 404

    return jsonify({
        "case_id": case.id,
        "analysis_result": case.analysis_result,
        "annotated_image": case.annotated_image,
        "video_path": case.video_path
    })    
