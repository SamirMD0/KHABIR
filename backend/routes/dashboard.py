from flask import Blueprint, render_template, redirect, url_for, request, current_app
from ..database.models import AccidentCase, db
import os
from flask_login import current_user, login_required
from sqlalchemy.orm import joinedload



# Blueprint setup
dashboard_bp = Blueprint('dashboard', __name__)

# Route for viewing one specific case
@dashboard_bp.route('/api/dashboard/<int:case_id>', endpoint='dashboard_route')
def dashboard_route(case_id):
    case = AccidentCase.query.get_or_404(case_id)
    return render_template('dashboard.html', case=case, is_admin=False)

# Admin dashboard for all annotated cases
@dashboard_bp.route('/api/dashboard/admin')
def admin_dashboard():
    cases = (
        AccidentCase.query
        .options(joinedload(AccidentCase.user))
        .filter(AccidentCase.annotated_image.isnot(None))
        .order_by(AccidentCase.id.desc())
        .all()
    )

    # 🧮 Add your stats here
    total_cases = AccidentCase.query.count()
    analyzed_cases = AccidentCase.query.filter(AccidentCase.status == 'analyzed').count()
    pending_cases = AccidentCase.query.filter(AccidentCase.status == 'pending').count()

    return render_template(
        'dashboard.html',
        cases=cases,
        is_admin=True,
        total_cases=total_cases,
        analyzed_cases=analyzed_cases,
        pending_cases=pending_cases
    )


# Route to delete a single case and its files
@dashboard_bp.route('/api/dashboard/delete/<int:case_id>', methods=['POST'], endpoint='delete_case')
def delete_case(case_id):
    case = AccidentCase.query.get_or_404(case_id)
    delete_case_files(case)
    db.session.delete(case)
    db.session.commit()
    return redirect(url_for('dashboard.admin_dashboard'))

# Route to delete all cases and associated files
@dashboard_bp.route('/api/dashboard/delete_all', methods=['POST'], endpoint='delete_all_cases')

def delete_all_cases():
    cases = AccidentCase.query.all()


    for case in cases:
        delete_case_files(case)
        db.session.delete(case)
    db.session.commit()
    return redirect(url_for('dashboard.admin_dashboard'))

# Helper to delete associated files of a case
def delete_case_files(case):
    if case.annotated_image:
        annotated_path = os.path.join(current_app.root_path, 'static', case.annotated_image)
        if os.path.exists(annotated_path):
            os.remove(annotated_path)

    for i in range(20):
        crop_path = os.path.join(current_app.root_path, 'static', 'CropImg', f"crop_{case.id}_{i}.jpg")
        if os.path.exists(crop_path):
            os.remove(crop_path)
