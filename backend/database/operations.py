from .models import db, AccidentCase
from datetime import datetime

def create_case(image_path):
    """Create a new accident case record"""
    new_case = AccidentCase(
        image_path=image_path,
        status='pending'
    )
    db.session.add(new_case)
    db.session.commit()
    return new_case

def update_case(case_id, updates):
    """Update an existing case"""
    case = AccidentCase.query.get(case_id)
    if not case:
        return None
        
    for key, value in updates.items():
        if hasattr(case, key):
            setattr(case, key, value)
    
    db.session.commit()
    return case

def get_case(case_id):
    """Retrieve a single case"""
    return AccidentCase.query.get(case_id)

def get_all_cases():
    """Retrieve all cases ordered by newest first"""
    return AccidentCase.query.order_by(AccidentCase.created_at.desc()).all()