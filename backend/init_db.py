from app import app
from database.models import db

def initialize_database():
    with app.app_context():
        # Create all database tables
        db.create_all()
        print("Database tables created successfully!")
        
        # Verify the database file was created
        import os
        db_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'accident.db')
        if os.path.exists(db_path):
            print(f"Database created at: {db_path}")
        else:
            print("Database file not found!")

if __name__ == '__main__':
    initialize_database()