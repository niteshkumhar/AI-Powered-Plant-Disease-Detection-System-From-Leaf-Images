from app import app, db
from sqlalchemy import text

with app.app_context():
    try:
        # This sends a direct command to SQLite to add the column
        db.session.execute(text('ALTER TABLE user ADD COLUMN reset_token VARCHAR(100)'))
        db.session.commit()
        print("Success! The 'reset_token' column has been added.")
    except Exception as e:
        print(f"Note: {e}")
        # If it says 'duplicate column', it means it's already there!