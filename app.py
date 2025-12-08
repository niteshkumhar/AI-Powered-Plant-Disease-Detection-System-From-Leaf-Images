import os
import json
import numpy as np
from PIL import Image
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from tensorflow.keras.models import load_model
from models import db, User, DiseaseInfo, PredictionHistory
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView

# --- App Initialization and Configuration ---
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_super_secret_key' # Change this!
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
db.init_app(app)

# --- Flask-Login Configuration ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Flask-Admin Configuration ---
class SecureModelView(ModelView):
    def is_accessible(self):
        return current_user.is_authenticated and current_user.email == 'admin@example.com' # Your admin email

admin = Admin(app, name='Admin Panel', template_mode='bootstrap3')
admin.add_view(SecureModelView(User, db.session))
admin.add_view(SecureModelView(DiseaseInfo, db.session))
admin.add_view(SecureModelView(PredictionHistory, db.session))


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
        if User.query.filter_by(email=request.form['email']).first():
            flash('Email address already exists')
            return redirect(url_for('register'))
        new_user = User(email=request.form['email'])
        new_user.set_password(request.form['password'])
        db.session.add(new_user)
        db.session.commit()
        flash('Thanks for registering! Please login.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    history = PredictionHistory.query.filter_by(user_id=current_user.id).order_by(PredictionHistory.timestamp.desc()).all()
    return render_template('dashboard.html', history=history)

@app.route('/predict', methods=['POST'])
@login_required
def predict():
    if model is None or not class_names:
        flash("Model is not loaded properly. Please check server logs.")
        return redirect(url_for('dashboard'))
    
    file = request.files.get('file')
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

@app.route('/disease/<disease_name>')
@login_required
def disease_info(disease_name):
    # This is a placeholder. You should populate the DiseaseInfo table in the admin panel.
    info = DiseaseInfo.query.filter_by(disease_name=disease_name).first()
    if not info:
        info = DiseaseInfo(
            disease_name=disease_name.replace('___', ' ').replace('_', ' '),
            symptoms="No information available. Please add details in the admin panel.",
            cause="No information available.",
            treatment="No information available."
        )
    return render_template('disease_info.html', info=info)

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


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)