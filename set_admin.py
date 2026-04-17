from app import app, db, User

with app.app_context():
    # REPLACE THIS with the email you actually use to log in
    target_email = 'leaflensai00@gmail.com' 
    
    user = User.query.filter_by(email=target_email).first()
    
    if user:
        user.is_admin = True # This sets the database flag
        db.session.commit()
        print(f"SUCCESS: {target_email} is now a permanent Admin!")
    else:
        print(f"ERROR: No user found with email {target_email}. Please register first!")

       