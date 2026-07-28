"""Simple script to run tests and print results."""
import sys
import os
import traceback

os.chdir(os.path.dirname(os.path.abspath(__file__)))

try:
    # Import the app to test it works
    from app import create_app, db
    print("✓ App import successful")
    
    app = create_app("testing")
    print("✓ App creation successful")
    
    with app.app_context():
        db.create_all()
        print("✓ Database tables created")
        
        from app.models.workout import Workout
        w = Workout(name="Test", description="test")
        db.session.add(w)
        db.session.commit()
        print(f"✓ Model operations working (created workout id={w.id})")
        
except Exception as e:
    print(f"✗ Error: {e}")
    traceback.print_exc()
    sys.exit(1)

print("\n--- All basic checks passed ---")

