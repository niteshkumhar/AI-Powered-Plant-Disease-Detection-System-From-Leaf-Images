import os
import json
import numpy as np
from PIL import Image
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from tensorflow.keras.models import load_model
from models import db, User, DiseaseInfo, PredictionHistory, AppFeedback
from flask_admin import Admin, AdminIndexView, expose
from flask_admin.contrib.sqla import ModelView
from flask import jsonify, request
from sqlalchemy import func # Add this to your imports at the top
import secrets
from sqlalchemy import text
from datetime import date
from flask_mail import Mail, Message
from dotenv import load_dotenv

# Load the .env file
load_dotenv()

app = Flask(__name__)

# Replace hardcoded strings with os.getenv()
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Email Config using the Vault
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = ('LeafLens AI Support', os.getenv('MAIL_USERNAME'))


db.init_app(app)
mail = Mail(app)


# --- Flask-Login Configuration ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = "Please log in to access the LeafLens AI Dashboard."
login_manager.login_message_category = "info" # This will show up as a blue alert

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Flask-Admin Configuration ---

# 1. Base Secure View (Handles Admin Access)
class SecureModelView(ModelView):
    def is_accessible(self):
        return current_user.is_authenticated and getattr(current_user, 'is_admin', False)

# 2. Specialized User View (User 1, User 2 Indexing + Search)
class UserAdminView(SecureModelView):
    column_searchable_list = ('email',)
    column_filters = ('is_admin', 'email')
    
    # This creates the "User 1", "User 2" display
    column_list = ('user_index', 'email', 'is_admin','reset_token')
    
    def _user_index_formatter(view, context, model, name):
        return f"User {model.id}"

    column_formatters = {
        'user_index': _user_index_formatter
    }
    
    column_labels = {
        'user_index': 'User Index',
        'email': 'Login Email',
        'reset_token': 'Active Recovery Token'
    }

# 3. Specialized Prediction History View (Search & Filters)
class PredictionHistoryAdmin(SecureModelView):
    # SEARCH: Search by disease name
    column_searchable_list = ['prediction_text']
    
    # FILTERS: Filter by disease, user ID, or time
    column_filters = ['prediction_text', 'user.id', 'timestamp']
    
    # Format the User column to show "User X"
    def _user_id_formatter(view, context, model, name):
        if model.user:
            return f"User {model.user.id}"
        return "N/A"

    column_formatters = {
        'user': _user_id_formatter
    }

    column_labels = {
        'prediction_text': 'Detected Disease',
        'user': 'Farmer/User Index',
        'timestamp': 'Scan Date'
    }

# 4. Admin Home Page View
class MyAdminIndexView(AdminIndexView):
    @expose('/')
    def index(self):
        # 1. The Stats Logic lives here!
        total_users = User.query.count()
        
        today = date.today()
        scans_today = PredictionHistory.query.filter(func.date(PredictionHistory.timestamp) == today).count()
        
        total_scans = PredictionHistory.query.count()

        # 2. Render the actual admin template with these variables
        return self.render('admin/index.html', 
                           total_users=total_users, 
                           scans_today=scans_today, 
                           total_scans=total_scans)
# 5. Initialize Admin
# Change your existing admin line to this:
admin = Admin(app, name='LeafLens AI Admin', template_mode='bootstrap4', 
              index_view=MyAdminIndexView())

# 6. Add Views (Connect the custom classes to the Database Tables)
admin.add_view(UserAdminView(User, db.session, name="User Management"))
admin.add_view(SecureModelView(DiseaseInfo, db.session, name="Disease Database Management"))
admin.add_view(PredictionHistoryAdmin(PredictionHistory, db.session, name="Prediction History"))
admin.add_view(SecureModelView(AppFeedback, db.session, name="User Feedback"))

# --- AI Model and Class Names Loading ---
try:
    model = load_model('plant_disease_model.h5')
    with open('class_names.json', 'r') as f:
        class_names = json.load(f)
except Exception as e:
    print(f"Error loading model or class names: {e}")
    model = None
    class_names = []

def preprocess_image(image_path, target_size=(224, 224)):
    img = Image.open(image_path)
    img = img.convert('RGB')
    img = img.resize(target_size)
    img_array = np.asarray(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = img_array / 255.0
    return img_array

# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and user.check_password(request.form['password']):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid email or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if User.query.filter_by(email=email).first():
            flash('Email address already exists', 'warning')
            return redirect(url_for('register'))

        # Create the user
        new_user = User(email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        # Try to send the email
        try:
            msg = Message('Welcome to LeafLens AI!', recipients=[email]) # Use variable 'email'
            msg.html = f"""
            <div style="font-family: sans-serif; text-align: center; padding: 30px;">
                <h1 style="color: #2d6a4f;">🌿 Welcome to the Future of Farming!</h1>
                <p>Hi {email},</p>
                <p>Thank you for joining <strong>LeafLens AI</strong>.</p>
                <a href="http://127.0.0.1:5000/login" style="background: #2d6a4f; color: white; padding: 12px 25px; text-decoration: none; border-radius: 50px; font-weight: bold; display: inline-block; margin-top: 20px;">Start Scanning Now</a>
            </div>
            """
            mail.send(msg)
            flash('Registration successful! Check your email.', 'success')
        except Exception as e:
            print(f"Mail Error: {e}")
            flash('Registered successfully, but welcome email failed.', 'info')

        return redirect(url_for('login')) # Only ONE return here

    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    # 1. Capture user details BEFORE logging out
    is_admin_user = current_user.is_admin
    username_prefix = current_user.email.split('@')[0]

    # 2. Perform the logout
    logout_user()

    # 3. Create the personalized message
    flash_msg = f"Successfully logged out. Have a nice day, {username_prefix}!"

    # 4. Context-Aware Redirection
    if is_admin_user:
        # If they were an admin, send them to the Admin Portal Login
        flash(flash_msg, 'info')
        return redirect(url_for('admin_login'))
    else:
        # If they were a regular user, send them to the Farmer Login
        flash(flash_msg, 'info')
        return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    # 1. Fetch the full history
    history = PredictionHistory.query.filter_by(user_id=current_user.id).order_by(PredictionHistory.timestamp.desc()).all()
    
    # 2. Get the counts for the chart (e.g., Apple Scab: 5, Healthy: 2)
    chart_data = db.session.query(
        PredictionHistory.prediction_text, 
        func.count(PredictionHistory.id)
    ).filter_by(user_id=current_user.id).group_by(PredictionHistory.prediction_text).all()

    # Convert to a format JavaScript can understand easily
    labels = [row[0].replace('___', ' ').replace('_', ' ') for row in chart_data]
    values = [row[1] for row in chart_data]

    return render_template('dashboard.html', 
                           history=history, 
                           chart_labels=labels, 
                           chart_values=values)


@app.route('/predict', methods=['POST'])
@login_required
def predict():
    if model is None or not class_names:
        flash("Model is not loaded properly. Please check server logs.")
        return redirect(url_for('dashboard'))
    
    file = request.files.get('image')
    if not file or file.filename == '':
        flash('No file selected')
        return redirect(url_for('dashboard'))

    try:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        processed_image = preprocess_image(filepath)
        prediction = model.predict(processed_image)
        predicted_class_index = np.argmax(prediction, axis=1)[0]
        confidence = float(np.max(prediction))
        predicted_class_name = class_names[predicted_class_index]

        # Save to history
        new_prediction = PredictionHistory(
            user_id=current_user.id,
            image_filename=filename,
            prediction_text=predicted_class_name,
            confidence=confidence
        )
        db.session.add(new_prediction)
        db.session.commit()

        return redirect(url_for('disease_info', disease_name=predicted_class_name))
    except Exception as e:
        flash(f'An error occurred: {e}')
        return redirect(url_for('dashboard'))

# --- ADMIN PANEL ROUTES (Added) ---

@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    # 1. ADD HEALTH CHECK HERE (Top of the function)
    db_status = "Online"
    try:
        db.session.execute(text('SELECT 1'))
    except Exception:
        db_status = "Offline"

    # 2. Your existing Redirect Logic
    if current_user.is_authenticated and current_user.is_admin:
        return redirect(url_for('admin.index'))
        
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        
        if user and user.check_password(request.form['password']):
            if user.is_admin:
                login_user(user)
                return redirect(url_for('admin.index'))
            else:
                flash('Access Denied: This portal is for Administrators only.', 'danger')
        else:
            flash('Invalid admin credentials.', 'danger')
            
    # 3. PASS THE STATUS TO THE TEMPLATE HERE
    return render_template('admin_login.html', db_status=db_status)

@app.route('/compare', methods=['POST'])
@login_required
def compare():
    previous_scan_id = request.form.get('previous_scan_id')
    file = request.files.get('image')

    if not file or file.filename == '' or not previous_scan_id:
        flash('Please select a previous scan and upload an image.', 'danger')
        return redirect(url_for('dashboard'))

    # Process new image (Same as your predict route)
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    img_ready = preprocess_image(filepath)
    predictions = model.predict(img_ready)
    score = np.max(predictions)
    disease_result = class_names[np.argmax(predictions)]

    # 1. Create new prediction object
    new_pred = PredictionHistory(
        image_filename=filename, 
        prediction_text=disease_result, 
        confidence=float(score), 
        user_id=current_user.id
    )
    
    # 2. Get old scan
    old_scan = PredictionHistory.query.get_or_404(previous_scan_id)

    # --- ADVANCED VALIDATION: CHECK IF SAME PLANT ---
    # Extract plant name (e.g., 'Apple' from 'Apple___Apple_scab')
    old_plant = old_scan.prediction_text.split('___')[0]
    new_plant = disease_result.split('___')[0]

    if old_plant != new_plant:
        flash(f"Comparison Error: You cannot compare a {old_plant} with a {new_plant}. Please choose the same plant type.", "warning")
        return redirect(url_for('dashboard'))

    # 3. Save to DB only if validation passes
    db.session.add(new_pred)
    db.session.commit()

    # 4. Fetch dynamic info from your backend database
    old_info = DiseaseInfo.query.filter_by(disease_name=old_scan.prediction_text).first()
    new_info = DiseaseInfo.query.filter_by(disease_name=new_pred.prediction_text).first()

    # 5. Logic flags for the template
    is_recovering = 'healthy' in new_pred.prediction_text.lower()
    is_same = old_scan.prediction_text == new_pred.prediction_text
    days_diff = abs((new_pred.timestamp - old_scan.timestamp).days)

    return render_template('comparison_results.html', 
                           prev=old_scan, curr=new_pred, 
                           prev_info=old_info, curr_info=new_info,
                           days_diff=days_diff, is_recovering=is_recovering, is_same=is_same)

@app.route('/disease/<disease_name>')
@login_required
def disease_info(disease_name):
    # This is a placeholder. You should populate the DiseaseInfo table in the admin panel.
    info = DiseaseInfo.query.filter_by(disease_name=disease_name).first()
    if not info:
        info = DiseaseInfo(
            disease_name=disease_name.replace('___', ' ').replace('_', ' '),
            symptoms="Information coming soon.",
            cause="Unknown",
            treatment="Consult an expert.",
            timeline="No timeline available yet."
        )
    return render_template('disease_info.html', disease=info)

@app.route('/feedback/<int:prediction_id>', methods=['POST'])
@login_required
def feedback(prediction_id):
    prediction = PredictionHistory.query.get_or_404(prediction_id)
    if prediction.user_id != current_user.id:
        return 'Unauthorized', 403
    
    prediction.feedback = request.form.get('feedback')
    db.session.commit()
    flash('Thank you for your feedback!')
    return redirect(url_for('dashboard'))

@app.route('/submit-app-feedback', methods=['POST'])
@login_required
def submit_app_feedback():
    try:
        # 1. Get data from the AJAX form
        rating_val = request.form.get('rating')
        comment_val = request.form.get('comment', '').strip()

        # 2. Validation: Ensure rating exists and is a valid number
        if not rating_val or not rating_val.isdigit():
            return jsonify({"status": "error", "message": "Rating is required"}), 400

        # 3. ANTI-SPAM CHECK: Check if this user sent the SAME comment in the last 60 seconds
        # This prevents the "37 entries in 1 second" issue you experienced.
        from datetime import datetime, timedelta
        one_minute_ago = datetime.utcnow() - timedelta(seconds=60)
        
        duplicate_check = AppFeedback.query.filter(
            AppFeedback.user_email == current_user.email,
            AppFeedback.comment == comment_val,
            AppFeedback.timestamp >= one_minute_ago
        ).first()

        if duplicate_check:
            return jsonify({"status": "error", "message": "Duplicate submission detected. Please wait a moment."}), 429

        # 4. Create and Save
        new_feedback = AppFeedback(
            rating=int(rating_val),
            comment=comment_val,
            user_email=current_user.email
        )
        
        db.session.add(new_feedback)
        db.session.commit()

        return jsonify({"status": "success"})
        
    except Exception as e:
        db.session.rollback() # Important: Roll back if the commit fails
        print(f"Submission Error: {e}") 
        return jsonify({"status": "error"}), 500
    

@app.route('/clear_history', methods=['POST'])
@login_required
def clear_history():
    # 1. Fetch all records for the current user
    user_history = PredictionHistory.query.filter_by(user_id=current_user.id).all()
    
    # 2. Optional: Delete the actual image files from the static folder
    for record in user_history:
        file_path = os.path.join(app.root_path, 'static/uploads', record.image_filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            
    # 3. Delete from Database
    PredictionHistory.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    
    flash('Your prediction history has been cleared successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        token_input = request.form.get('token')

        # STEP 1: User requests a token
        if email and not token_input:
            user = User.query.filter_by(email=email).first()
            if user:
                token = secrets.token_hex(4).upper()
                user.reset_token = token
                db.session.commit()

                try:
                    msg = Message('Password Recovery Token - LeafLens AI', recipients=[email])
                    msg.html = f"<h2>Your Token: {token}</h2>"
                    mail.send(msg)
                    flash('A recovery token has been sent to your email.', 'info')
                except Exception as e:
                    flash('Error sending email. Please try again later.', 'danger')
            else:
                flash('Email not found in our database.', 'warning')
        
        # STEP 2: User submits the token from the input box
        elif token_input:
            user = User.query.filter_by(reset_token=token_input).first()
            if user:
                # Direct redirect to the reset page using the valid token
                return redirect(url_for('reset_password', token=token_input))
            else:
                flash('Invalid or expired token. Please try again.', 'danger')

    return render_template('forgot_password.html')

@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    # 1. Find user by token
    user = User.query.filter_by(reset_token=token).first_or_404()
    
    if request.method == 'POST':
        new_password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if not new_password or new_password != confirm_password:
            flash('Passwords must match and cannot be empty.', 'warning')
            # Redirecting back to same page if error
            return redirect(url_for('reset_password', token=token))
        
        # 2. Update and Clear Token
        user.set_password(new_password)
        user.reset_token = None 
        db.session.commit()
        
        flash('Password updated successfully! Please login.', 'success')
        # 3. THIS IS THE REDIRECT
        return redirect(url_for('login')) 
        
    # IMPORTANT: Pass 'token' to the template
    return render_template('reset_password.html', token=token)
    
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)