from flask import Blueprint, request, jsonify, current_app
from ..database.models import db, AccidentCase
from .generate_video import generate_simulation_video
import os

generate_bp = Blueprint('generate', __name__)

@generate_bp.route('/generate-simulation-video/<int:case_id>', methods=['POST'])
def generate_video_route(case_id):
    case = AccidentCase.query.get_or_404(case_id)

    # Get AI-based vehicle list from analysis_context
    vehicle_context = case.analysis_context.get("vehicle_colors", []) if case.analysis_context else []

    if not vehicle_context:
        return jsonify({"success": False, "error": "No vehicle data from analysis context"}), 400

    vehicles = []
    for v in vehicle_context:
        # Determine start positions based on role/type (for demo, just alternate)
        default_starts = [(0, 180), (640, 250), (0, 120), (640, 100)]
        idx = vehicle_context.index(v) % len(default_starts)

        vehicles.append({
            "type": v.get("type", "car"),
            "color": v.get("color", "gray"),
            "action": "straight",  # Optional: detect based on damage or user role
            "start": default_starts[idx]
        })

    scene_data = {
        "vehicles": vehicles,
        "collision_time": 3.0,
        "collision_point": (320, 200),
        "duration": 6
    }

    output_dir = os.path.join(current_app.root_path, 'static', 'results')
    os.makedirs(output_dir, exist_ok=True)
    video_filename = f"simulation_{case.id}.mp4"
    video_path = os.path.join(output_dir, video_filename)

    try:
        generate_simulation_video(scene_data, video_path)
        case.video_path = f"results/{video_filename}"
        db.session.commit()

        return jsonify({
            "success": True,
            "video_path": case.video_path
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
