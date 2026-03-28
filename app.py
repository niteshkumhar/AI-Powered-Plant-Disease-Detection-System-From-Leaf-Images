import json, warnings,  os, secrets
import numpy as np
from PIL import Image
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify # Make sure jsonify is here!
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from tensorflow.keras.models import load_model
from models import db, User, DiseaseInfo, PredictionHistory, AppFeedback, ChatMessage 
from flask_admin import Admin, AdminIndexView, expose
from flask_admin.contrib.sqla import ModelView
from sqlalchemy import func, text 
from datetime import date
from flask_mail import Mail, Message
from dotenv import load_dotenv
import google.generativeai as genai


os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2' 
os.environ['SQLALCHEMY_SILENCE_UBER_WARNING'] = '1'
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", message=".*SQLALCHEMY_TRACK_MODIFICATIONS.*")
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
# app.config['GEMINI_API'] = os.getenv('GEMINI_API')

db.init_app(app)
mail = Mail(app)
# Temporary Diagnostic Code
# --- 1. CONFIGURATION LAYER ---
api_key = os.getenv('GEMINI_API')
ai_model = None  # Initialize as None to prevent NameError

# --- IMPROVED NEURAL INITIALIZATION ---
if not api_key:
    print("❌ ERROR: 'GEMINI_API' not found in .env! Check your file.")
else:
    try:
        # STEP A: THE HANDSHAKE (Must happen first!)
        genai.configure(api_key=api_key)
        # print("🔑 Authentication Handshake... Complete.")

        # STEP B: DISCOVERY (Authorized to see models now)
        # print("🔍 Optimizing Neural Engine for Speed...")
        models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        
        if models:
            # PRIORITIZE FLASH: Higher quota, better for live demos
            best_model = next((m for m in models if "flash" in m), 
                         next((m for m in models if "pro" in m), models[0]))
            
            # STEP C: INITIALIZE MODEL
            ai_model = genai.GenerativeModel(best_model)
            # print(f"✅ Neural Engine Active: Using {best_model} (High-Quota Mode)")
        else:
            print("❌ No compatible models found.")

    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        
# --- 2. CHATBOT ROUTE ---
@app.route('/ask_admin', methods=['POST'])
def ask_admin():
    if not current_user.is_authenticated:
        return jsonify({"reply": "Session expired. Please log in again."}), 401

    # 1. DATA GATHERING: Get the latest scan from this specific user
    latest_scan = PredictionHistory.query.filter_by(user_id=current_user.id).order_by(PredictionHistory.timestamp.desc()).first()

    scan_info = "No recent scans found."
    if latest_scan:
        # Clean up the text (e.g., "Tomato___Early_blight" becomes "Tomato Early blight")
        clean_result = latest_scan.prediction_text.replace("___", " ").replace("_", " ")
        
        display_confidence = latest_scan.confidence
        if display_confidence <= 1.0:
            display_confidence *= 100

        scan_info = (
            f"The user's most recent scan identified: {clean_result}. "
            f"The detection confidence was {display_confidence:.1f}%."
        )

    user_message = request.json.get("message")
    
    # 2. SAVE USER MESSAGE: Ensure it's pinned to their ID
    new_msg = ChatMessage(user_id=current_user.id, role='user', content=user_message)
    db.session.add(new_msg)

    # 3. CONSOLIDATED PROMPT: Giving the AI its 'Brain' and 'Eyes'
    system_instructions = (
        "Role: You are 'The Architect', Lead Developer of the LeafLens Team in Ahmedabad. "
        "Tone: Professional, expert, and highly concise. "
        "Rule 1: NEVER say you cannot see files or images. We have already provided the scan data to you. "
        "Rule 2: Keep responses under 50 words unless specifically asked for a detailed guide. "
        "Rule 3: Use 'We' (the team) instead of 'I'. "
        f"DATA: {scan_info} "
        "Format: Jump directly into the answer. No 'Greetings from the team' fluff unless it's the first message."
    )
    
    try:
        # THE FIX: We now pass the combined instructions and user message
        full_query = f"{system_instructions}\n\nFarmer's Question: {user_message}\n\nArchitect's Concise Response:"
        response = ai_model.generate_content(full_query)
        ai_reply = response.text

        # 4. SAVE AI RESPONSE: Persistent history
        new_reply = ChatMessage(user_id=current_user.id, role='assistant', content=ai_reply)
        db.session.add(new_reply)
        db.session.commit()

        return jsonify({"reply": ai_reply})

    except Exception as e:
        print(f"Neural Error: {e}")
        db.session.rollback() # Safety first!
        return jsonify({"reply": "The Leaflens AI is currently unstable. Please try again shortly."}), 500

# NEW ROUTE: Load chat on login
@app.route('/get_chat_history')
@login_required
def get_chat_history():
    history = ChatMessage.query.filter_by(user_id=current_user.id).order_by(ChatMessage.timestamp.asc()).all()
    return jsonify([{"role": m.role, "content": m.content} for m in history])

# NEW ROUTE: Delete chat
@app.route('/delete_chat', methods=['POST'])
@login_required
def delete_chat():
    ChatMessage.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    return jsonify({"status": "cleared"})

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

# --- Specialized Prediction History View (Updated with Scan ID) ---
class PredictionHistoryAdmin(SecureModelView):
    column_searchable_list = ['prediction_text']
    column_filters = ['prediction_text', 'user.id', 'timestamp']
    
    # 1. Define the specific columns to show in the table
    column_list = ('id', 'user', 'image_filename', 'prediction_text', 'confidence', 'feedback', 'timestamp')

    # 2. Formatter to turn "38" into "#LL-38" just like the report
    def _scan_id_formatter(view, context, model, name):
        return f"#LL-{model.id}"

    def _user_id_formatter(view, context, model, name):
        if model.user:
            return f"User {model.user.id}"
        return "N/A"

    column_formatters = {
        'id': _scan_id_formatter,
        'user': _user_id_formatter
    }

    # 3. Rename columns for the admin display
    column_labels = {
        'id': 'Scan ID',
        'prediction_text': 'Detected Disease',
        'user': 'Farmer/User Index',
        'timestamp': 'Scan Date'
    }
    
    # Automatically show the newest scans at the top
    column_default_sort = ('timestamp', True)

# 4. Admin Home Page View
class MyAdminIndexView(AdminIndexView):
    @expose('/')
    def index(self):
        # 1. Existing System Stats
        total_users = User.query.count()
        total_scans = PredictionHistory.query.count()
        
        # Scans Today logic
        scans_today = PredictionHistory.query.filter(
            func.date(PredictionHistory.timestamp) == date.today()
        ).count()

        # 2. NEW: Feedback Analytics Logic
        # We calculate the average of the 'rating' column
        avg_rating = db.session.query(func.avg(AppFeedback.rating)).scalar() or 0
        total_feedback = db.session.query(func.count(AppFeedback.id)).scalar() or 0

        # 3. Render the existing admin/index.html with all 5 variables
        return self.render('admin/index.html', 
                           total_users=total_users,
                           scans_today=scans_today,
                           total_scans=total_scans,
                           avg_rating=round(float(avg_rating), 1), 
                           total_feedback=total_feedback)
    
class ChatMessageAdminView(ModelView):
    column_list = ('user_id', 'role', 'content', 'timestamp')
    column_filters = ('user_id', 'role', 'timestamp')
    column_searchable_list = ('content',)
    column_default_sort = ('timestamp', True) # Latest messages at the top
    can_create = False # Admin shouldn't "fake" messages
    edit_modal = True # Opens edit in a nice popup
    
    # Customize the name of the 'User ID' column to look better
    column_labels = {
        'user_id': 'Farmer ID',
        'content': 'Message Text'
    }

# 5. Initialize Admin
# Change your existing admin line to this:
admin = Admin(app, name='LeafLens AI Admin', template_mode='bootstrap4', 
              index_view=MyAdminIndexView())

# 6. Add Views (Connect the custom classes to the Database Tables)
admin.add_view(UserAdminView(User, db.session, name="User Management"))
admin.add_view(SecureModelView(DiseaseInfo, db.session, name="Disease Database Management"))
admin.add_view(PredictionHistoryAdmin(PredictionHistory, db.session, name="Prediction History"))
admin.add_view(SecureModelView(AppFeedback, db.session, name="User Feedback"))
admin.add_view(ChatMessageAdminView(ChatMessage, db.session, name="Chat Analytics", category="Management"))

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

# Add these functions to your app.py
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            # --- THE ADMIN RESTRICTION ---

            if user.is_admin:
                # get_flashed_messages()
                flash('Access Denied: Admin accounts must log in via the Administrative Portal.', 'warning')
                return redirect(url_for('login'))
            
            # If not an admin, proceed with normal user login
            login_user(user)
            # flash('Welcome back to LeafLens AI!', 'success')
            return redirect(url_for('dashboard'))
        
        else:
            flash('Invalid email or password. Please try again.', 'danger')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        # --- 1. CAPTURE ALL FORM DATA ---
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password') # Add this line
        name = request.form.get('name', 'Farmer') 

        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register'))
        
        # --- 3. CHECK FOR EXISTING USER ---
        if User.query.filter_by(email=email).first():
            flash('Email address already exists', 'warning')
            return redirect(url_for('register'))

        # --- 4. CREATE AND SAVE THE USER ---
        new_user = User(email=email)
        # new_user.name = name 
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        # --- 5. SEND THE PREMIUM WELCOME EMAIL ---
        try:
            msg = Message('Welcome to LeafLens AI - Your Farming Partner', recipients=[email])
            
            msg.html = f"""
            <div style="font-family: 'Inter', sans-serif; max-width: 600px; margin: auto; border: 1px solid #e1e8e5; border-radius: 20px; overflow: hidden; background-color: #ffffff; box-shadow: 0 10px 30px rgba(0,0,0,0.05);">
                <div style="background: linear-gradient(135deg, #132a13 0%, #1b4332 100%); padding: 40px 20px; text-align: center; color: white;">
                    <h1 style="margin: 0; font-size: 26px; letter-spacing: 1px;">Welcome to LeafLens AI!</h1>
                    <p style="opacity: 0.9; margin-top: 10px; font-size: 16px;">Protecting your crops with the power of Artificial Intelligence.</p>
                </div>

                <div style="padding: 30px; background-color: #ffffff;">
                    <p style="font-size: 1.1rem; color: #1a1a1a;">Hello <b>{email}</b>,</p>
                    <p style="color: #555; line-height: 1.6;">Thank you for joining our community. LeafLens AI is designed to help farmers in India and beyond achieve healthier yields using state-of-the-art computer vision.</p>
                    
                    <h4 style="color: #2d6a4f; text-transform: uppercase; letter-spacing: 1px; font-size: 0.8rem; margin-top: 30px; border-bottom: 2px solid #f1f8f5; padding-bottom: 5px; display: inline-block;">What can you do now?</h4>
                    
                    <div style="margin-top: 20px;">
                        <div style="background: #f8faf9; padding: 15px; border-radius: 12px; border-left: 4px solid #2d6a4f; margin-bottom: 15px;">
                            <b style="color: #1a1a1a;">🔍 Instant Diagnosis</b><br>
                            <span style="font-size: 0.85rem; color: #666;">Upload a leaf photo and get AI results in seconds.</span>
                        </div>
                        <div style="background: #f8faf9; padding: 15px; border-radius: 12px; border-left: 4px solid #2d6a4f; margin-bottom: 15px;">
                            <b style="color: #1a1a1a;">📈 Scan History</b><br>
                            <span style="font-size: 0.85rem; color: #666;">Track your plant health over time in your personal dashboard.</span>
                        </div>
                        <div style="background: #f8faf9; padding: 15px; border-radius: 12px; border-left: 4px solid #2d6a4f;">
                            <b style="color: #1a1a1a;">🌿 Sustainable Tips</b><br>
                            <span style="font-size: 0.85rem; color: #666;">Get actionable advice to treat plant diseases naturally.</span>
                        </div>
                    </div>

                    <div style="text-align: center; margin: 40px 0;">
                        <a href="{url_for('login', _external=True)}" 
                           style="background: #2d6a4f; color: white; padding: 16px 35px; text-decoration: none; border-radius: 30px; font-weight: bold; display: inline-block; box-shadow: 0 4px 15px rgba(45,106,79,0.3);">
                           Go to My Dashboard
                        </a>
                    </div>
                </div>

                <div style="background-color: #f1f8f5; padding: 25px; text-align: center; border-top: 1px solid #e1e8e5;">
                    <p style="font-size: 0.8rem; color: #999; margin: 0; line-height: 1.5;">
                        &copy; 2026 LeafLens AI | Developed by Nitesh, Vaibhav & Risheet<br>
                        FCAIT Integrated M.Sc(IT) | Ahmedabad, Gujarat
                    </p>
                </div>
            </div>
            """
            mail.send(msg)
            flash('Welcome to the LeafLens AI community! Check your email to get started.', 'success')
        except Exception as e:
            print(f"Welcome Mail Error: {e}")
            flash('Account created, but we couldn\'t send the welcome email.', 'info')

        return redirect(url_for('login'))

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
        flash(flash_msg, 'success')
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

        if not current_user.feedback_given:
            session['show_feedback'] = True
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
        flash(f"Comparison Error: You cannot compare a {old_plant} with a {new_plant}. Please choose the same plant type.", "tracker_error")
        return redirect(url_for('dashboard'))

    # 3. Save to DB only if validation passes
    db.session.add(new_pred)
    db.session.commit()
    if not current_user.feedback_given:
        session['show_feedback'] = True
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
    
    feedback_value = request.form.get('feedback')
    prediction.feedback = feedback_value
    
    db.session.commit()
    flash(f"Thank you for your feedback! We've recorded this scan as {feedback_value}.", "success")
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
        
        current_user.feedback_given = True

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
        token_input = request.form.get('token', '').strip()

        # STEP 1: User requests a token (The AJAX / JSON part)
        if email and not token_input:
            user = User.query.filter_by(email=email).first()
            if user:
                # 1. Generate and save token
                token = secrets.token_hex(4).upper()
                user.reset_token = token
                db.session.commit()

                # 2. Generate a Direct Action Link (Absolute URL)
                # _external=True is critical to make the link work outside your app
                reset_link = url_for('reset_password', token=token, _external=True)

                try:
                    # 3. Create the Premium HTML Email
                    msg = Message('Password Recovery - LeafLens AI', recipients=[email])
                    msg.html = f"""
                    <div style="font-family: 'Inter', sans-serif; max-width: 500px; margin: auto; padding: 25px; border: 1px solid #e1e8e5; border-radius: 15px; background-color: #ffffff;">
                        <div style="text-align: center; margin-bottom: 20px;">
                            <h2 style="color: #2d6a4f; margin: 0;">LeafLens AI</h2>
                            <p style="color: #666; font-size: 0.9rem;">Security Verification</p>
                        </div>
                        
                        <p>Hello,</p>
                        <p>We received a request to reset your password. You can do this immediately by clicking the button below:</p>
                        
                        <div style="text-align: center; margin: 35px 0;">
                            <a href="{reset_link}" 
                               style="background: #2d6a4f; color: white; padding: 14px 30px; text-decoration: none; border-radius: 30px; font-weight: bold; display: inline-block; box-shadow: 0 4px 10px rgba(45,106,79,0.3);">
                               Reset My Password
                            </a>
                        </div>
                        
                        <div style="background-color: #f8faf9; padding: 15px; border-radius: 10px; text-align: center;">
                            <p style="margin-bottom: 5px; color: #666; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 1px;">Manual Token</p>
                            <b style="font-size: 1.5rem; color: #1a1a1a; letter-spacing: 4px;">{token}</b>
                        </div>
                        
                        <p style="font-size: 0.85rem; color: #999; margin-top: 25px; text-align: center;">
                            If you didn't request this, you can safely ignore this email.<br>
                            <b>FCAIT IMScIT Project | Ahmedabad</b>
                        </p>
                    </div>
                    """
                    mail.send(msg)
                    
                    return jsonify({
                        "status": "success", 
                        "message": "A recovery link and token have been sent to your email."
                    })
                except Exception as e:
                    print(f"Mail Server Error: {e}")
                    return jsonify({
                        "status": "error", 
                        "message": "Mail server connection failed. Check your Ahmedabad server."
                    }), 500
            else:
                return jsonify({
                    "status": "warning", 
                    "message": "Email not found in our database."
                }), 404
        
        # STEP 2: User manually submits the token (The full page redirect)
        elif token_input:
            user = User.query.filter_by(reset_token=token_input).first()
            if user:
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

@app.route('/skip-feedback', methods=['POST'])
@login_required
def skip_feedback():
    try:
        # Mark the user as having 'given' feedback so the modal stops appearing
        current_user.feedback_given = True
        db.session.commit()
        return jsonify({"status": "success"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error"}), 500
        
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)