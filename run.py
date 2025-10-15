"""
Smart Data Packet AD-HOC Routing Protocol
Run script to set up the database and start the application
"""

import os
import sys
import subprocess

def main():
    print("Smart Data Packet AD-HOC Routing Protocol")
    print("========================================")
    
    # Check if virtual environment is activated
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("Virtual environment not activated. Please activate it first.")
        print("Run: .\venv\Scripts\activate (Windows) or source venv/bin/activate (Linux/Mac)")
        return
    
    # Check if database setup is needed
    setup_db = input("Do you want to set up/reset the database? (y/n): ").lower() == 'y'
    
    if setup_db:
        print("\nSetting up database...")
        try:
            import db_setup
            db_setup.create_database()
            print("Database setup completed successfully.")
        except Exception as e:
            print(f"Error setting up database: {e}")
            return
    
    # Run the application
    print("\nStarting the application...")
    try:
        from app import app
        app.run(debug=True)
    except Exception as e:
        print(f"Error starting the application: {e}")
        return

if __name__ == "__main__":
    main()