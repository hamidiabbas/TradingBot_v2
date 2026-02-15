"""Initialize database schema"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database.connection import create_engine, Base
from src.database.models import *  # Import all models

def init_db():
    """Initialize database schema"""
    engine = create_engine()
    Base.metadata.create_all(engine)
    print("Database initialized successfully!")

if __name__ == "__main__":
    init_db()
