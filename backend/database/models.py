from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy import JSON
from werkzeug.security import generate_password_hash, check_password_hash
import pickle
from sqlalchemy.dialects.sqlite import BLOB
import numpy as np

db = SQLAlchemy()

class AccidentCase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # Link to User
    
    image_path = db.Column(db.String(255))
    image_hash = db.Column(db.String(64), index=True)
    video_path = db.Column(db.String(255))
    status = db.Column(db.String(50), default='pending')
    analysis_result = db.Column(db.Text)
    cross_analysis_result = db.Column(db.Text)
    detection_summary = db.Column(db.Text)
    vehicle_color = db.Column(db.String(50))
    vehicle_type = db.Column(db.String(50))
    user_role = db.Column(db.String(50))
    damage_location = db.Column(db.String(100))
    damage_details = db.Column(db.String(255))
    witness_observation = db.Column(db.Text)
    expert_notes = db.Column(db.Text)
    number_of_vehicles = db.Column(db.String(20))
    saw_collision = db.Column(db.String(10))
    annotated_image = db.Column(db.String(255))
    analyzed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    analysis_context = db.Column(JSON)
    embedding = db.Column(BLOB, nullable=True)

    # Define relationship to User
    user = db.relationship('User', back_populates='cases')

    def __repr__(self):
        return f'<AccidentCase {self.id} - {self.status}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'image_path': self.image_path,
            'video_path': self.video_path,
            'status': self.status,
            'analysis_result': self.analysis_result,
            'detection_summary': self.detection_summary,
            'vehicle_color': self.vehicle_color,
            'vehicle_type': self.vehicle_type,
            'user_role': self.user_role,
            'damage_location': self.damage_location,
            'damage_details': self.damage_details,
            'created_at': self.created_at.isoformat(),
            'analyzed_at': self.analyzed_at.isoformat() if self.analyzed_at else None
        }


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

    # Link to AccidentCase
    cases = db.relationship('AccidentCase', back_populates='user', cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):  
        return check_password_hash(self.password_hash, password)
