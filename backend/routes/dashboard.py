from flask import Blueprint, render_template, redirect, url_for, request, current_app, jsonify, session
from ..database.models import AccidentCase, db, User
import os
from ..utils.auth_decorators import admin_required, login_required, get_current_user_id
from sqlalchemy.orm import joinedload


# Blueprint setup
dashboard_bp = Blueprint('dashboard', __name__)

# Route for viewing one specific case (user-specific)
@dashboard_bp.route('/api/dashboard/<int:case_id>', endpoint='dashboard_route')
@login_required
def dashboard_route(case_id):
    """View a specific case - user can view their own or admin can view any."""
    user_id = get_current_user_id()
    case = AccidentCase.query.get_or_404(case_id)
    user = User.query.get(user_id)
    
    # Only allow user to view their own case OR if admin
    if case.user_id != user_id and not user.is_admin:
        return jsonify({'error': 'Forbidden - Cannot view other user\'s cases'}), 403
    
    return render_template('dashboard.html', case=case, is_admin=user.is_admin)


# ⚠️ CRITICAL: Admin dashboard REQUIRES server-side authentication
@dashboard_bp.route('/api/dashboard/admin', endpoint='admin_dashboard')
@admin_required  # ✅ SERVER-SIDE validation - cannot be bypassed by localStorage
def admin_dashboard():
    """
    Admin-only dashboard showing all analyzed cases.
    ⚠️ This endpoint is protected by @admin_required decorator.
    Browser localStorage cannot bypass server-side checks.
    """
    cases = (
        AccidentCase.query
        .options(joinedload(AccidentCase.user))
        .filter(AccidentCase.annotated_image.isnot(None))
        .order_by(AccidentCase.id.desc())
        .all()
    )

    # Calculate stats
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


# ⚠️ CRITICAL: Delete routes REQUIRE admin authorization
@dashboard_bp.route('/api/dashboard/delete/<int:case_id>', methods=['POST'], endpoint='delete_case')
@admin_required  # ✅ SERVER-SIDE validation
def delete_case(case_id):
    """Delete a single case - admin only."""
    case = AccidentCase.query.get_or_404(case_id)
    delete_case_files(case)
    db.session.delete(case)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Case deleted'}), 200


@dashboard_bp.route('/api/dashboard/delete_all', methods=['POST'], endpoint='delete_all_cases')
@admin_required  # ✅ SERVER-SIDE validation
def delete_all_cases():
    """Delete all cases - admin only."""
    cases = AccidentCase.query.all()
    for case in cases:
        delete_case_files(case)
        db.session.delete(case)
    db.session.commit()
    return jsonify({'success': True, 'message': 'All cases deleted'}), 200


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
