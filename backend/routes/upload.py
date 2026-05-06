import os
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from datetime import datetime
from ..database.models import db, AccidentCase
from ..database.models import User
import hashlib


upload_bp = Blueprint('upload', __name__)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def compute_image_hash(path):
    with open(path, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


@upload_bp.route('/upload', methods=['POST'])
def upload_file():
    print("========== UPLOAD DEBUG ==========")
    print("FORM DATA:", request.form)
    print("FILES:", request.files)
    print("==================================")


    user_id = request.form.get('user_id')

    if not user_id:
        return jsonify({'error': 'Missing user ID'}), 400

    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'error': 'User ID must be an integer'}), 400

    # Validate user exists
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'Invalid user ID'}), 400


    if 'image' not in request.files:
        return jsonify({'error': 'No file part in request'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if not file or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed types: png, jpg, jpeg, webp'}), 400

    try:
        # Parse form fields
        vehicle_type = request.form.get('vehicle_type', '').strip()
        vehicle_color = request.form.get('vehicle_color', '').strip()
        user_role = request.form.get('user_role', '').strip()
        damage_location = request.form.get('damage_location', '').strip()
        damage_details = request.form.get('damage_details', '').strip()
        
        

        # New fields
        witness_observation = request.form.get('witness_observation', '').strip()
        expert_notes = request.form.get('expert_notes', '').strip()
        number_of_vehicles = request.form.get('number_of_vehicles', '').strip()
        saw_collision = request.form.get('saw_collision', '').strip()  # 'yes' or 'no'

        # Save image
        original_filename = secure_filename(file.filename)
        filename = f"{datetime.now().timestamp()}_{original_filename}"

        upload_folder = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)

        save_path = os.path.join(upload_folder, filename)
        file.save(save_path)
        file_hash = compute_image_hash(save_path)


        # Create AccidentCase
        case = AccidentCase(
    user_id=user_id,
    image_path=save_path,
    image_hash=file_hash,
    status='uploaded',
    analysis_result=None,
    video_path=None,
    vehicle_type=vehicle_type,
    vehicle_color=vehicle_color,
    user_role=user_role,
    damage_location=damage_location,
    damage_details=damage_details,
    witness_observation=witness_observation,
    expert_notes=expert_notes,
    number_of_vehicles=number_of_vehicles,
    saw_collision=saw_collision
)


        db.session.add(case)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Image uploaded successfully',
            'case_id': case.id,
            'file_path': save_path,
            'status': case.status,
            'timestamp': case.created_at.isoformat()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': 'Failed to process upload',
            'details': str(e)
        }), 500
