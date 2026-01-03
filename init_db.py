"""
Database initialization script using Flask-Migrate.
This script initializes the migrations repository and creates the initial migration.
After running this, use: flask db upgrade
"""
from app import create_app
from flask_migrate import init, migrate, upgrade
import os
import sys

def init_database():
    """Initialize Flask-Migrate and create initial migration"""
    app = create_app('development')
    
    with app.app_context():
        # Check if migrations directory exists
        migrations_dir = os.path.join(os.path.dirname(__file__), 'migrations')
        
        if not os.path.exists(migrations_dir):
            print("Initializing Flask-Migrate repository...")
            init()
            print("Migration repository created!")
        
        print("Creating initial migration...")
        migrate(message='Initial migration')
        print("Initial migration created!")
        
        print("\nTo apply the migration, run: flask db upgrade")
        print("Or use: pipenv run flask db upgrade")

if __name__ == '__main__':
    init_database()

