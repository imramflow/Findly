#!/usr/bin/env python
"""
Database initialization script
Run this once to create all tables
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import create_app
from backend.models import db

def init_database():
    """Initialize database tables"""
    app = create_app()

    with app.app_context():
        print('Creating database tables...')
        db.create_all()
        print('✅ Database initialized successfully!')

        # Print table info
        print('\nCreated tables:')
        for table in db.metadata.tables.keys():
            print(f'  - {table}')

if __name__ == '__main__':
    init_database()
