# LeafLens AI — Intelligent Plant Disease Detection System 🌿

LeafLens AI is an advanced, end-to-end computer vision and web application engineered to empower farmers with instant, localized crop disease diagnostics. Built utilizing a hybrid deep learning architecture, the platform combines a custom convolutional neural network trained locally with a cutting-edge cloud-based Large Language Model (LLM) neural bridge to deliver highly accurate treatments and predictive insights.

---

## 📸 Project Screenshots & Architecture

### 1. Main Application Dashboard
*The responsive user matrix providing real-time data visualization of aggregate farmer scan history.*
![Dashboard View](screenshots/dashboard_preview.png)

### 2. Deep Learning Diagnostic Engine
*The live prediction verification interface executing advanced pattern classification on crop foliage.*
![Diagnosis Interface](screenshots/diagnostic_report.png)

### 3. Leafliy AI Copilot (Draggable Chat Widget)
*The highly flexible, spatial-aware AI chatbot helping farmers navigate treatment timelines dynamically.*
![AI Architect Window](screenshots/leafliy_copilot.png)

---

## 🛠️ Tech Stack & Architecture Matrix

| Layer | Technology Implemented | Description |
| :--- | :--- | :--- |
| **Frontend UI** | HTML5, CSS3 (Custom Glassmorphic Variables), Bootstrap 5, Animate.css | High-fidelity responsive dashboard optimized for field usage. |
| **Backend Core** | Python, Flask WSGI Runtime, Werkzeug | Robust handling of relational routing structures and file streams. |
| **Database** | SQLAlchemy ORM, SQLite3 | Relational management of user credentials, feedback loops, and scan records. |
| **AI Neural Core** | TensorFlow, Keras (`.h5` Architecture) | Local pipeline performing primary feature extraction. |
| **Cloud Bridge** | Gemini 1.5 Flash API, Google Generative AI | Advanced natural language parser supplying prescriptive crop care. |

---

## 📂 System File Architecture

Below is the exact directory mapping of the local development pipeline:

```text
PLANT-DISEASE-APP-DEMO/
│
├── instance/
│   └── database.db                     # Local SQLite Relational Database Storage
│
├── New Plant Diseases Dataset(Augmented)/
│   ├── train/                          # Local Training Dataset Directory
│   └── valid/                          # Local Validation Dataset Directory
│
├── static/
│   └── uploads/                        # Local storage for uploaded input leaf images
│
├── templates/                          # Jinja2 Dynamic HTML Layout Views
│   ├── admin/                          # Administrative Dashboard templates
│   ├── 404.html                        # Global Custom 404 Interceptor Page
│   ├── admin_login.html                # Admin Portal Entry Gate
│   ├── base.html                       # Global Core UI Skeleton & JS Components
│   ├── comparison_results.html         # Side-by-Side Structural Analytics Report
│   ├── dashboard.html                  # Main User Scanner Dashboard & Chart.js Metrics
│   ├── disease_info.html               # Individualized Botanical Pathology Breakdowns
│   ├── forgot_password.html            # Credential Recovery Verification
│   ├── index.html                      # System Landing Page
│   ├── login.html                      # Secure User Session Access Gate
│   ├── register.html                   # Account Provisioning View
│   ├── report_issue.html               # Decoupled Public Support Ticket Page
│   └── reset_password.html             # Secure Password Reset Execution
│
├── venv/                               # Python Isolated Virtual Environment Runtime
├── .env                                # Secure Environment Keys (Masked via .gitignore)
├── .gitignore                          # Strict Version Control Exclusions
├── app.py                              # Core Application Controller & Local Web Routes
├── class_names.json                    # Indexed Key-Value Dictionary of Crop/Disease Labels
├── database.db                         # Fallback/Primary Relational Database instance
├── models.py                           # SQLAlchemy Relational Database Schemas
├── plant_disease_model.h5              # Compiled Local Model Weights
├── requirements.txt                    # Explicit Local Pipeline Package Dependencies
├── set_admin.py                        # Administrative Credentials Provisioning Script
└── train_model.py                      # Local Model Execution & Training Routine Script
```
---

## 📊 Dataset Reference & Model Training

The predictive logic and prompt matrix engineered for this platform map natively to standard botanical benchmarking sets. If you want to train the local model (`plant_disease_model.h5`) or reproduce the high-dimensional feature spaces using `train_model.py`, follow the dataset blueprint below.

### 🗂️ Core Dataset Information
* **Primary Source:** [Plant Diseases Dataset (New)](https://kaggle.com/datasets/13a3275af4ba5dcf6dd107b0958cd494194d857424f139678ecc259f644fec07)
* **Scale:** Over **87,000 high-resolution images** covering healthy and anomalous botanical specimens.
* **Granularity:** Structured into **38 distinct classes** mapping unique combinations of 14 separate crop varieties (Tomato, Potato, Corn, Apple, Grape, Orange, etc.) against specific bacterial, fungal, viral, or environmental pathologies.

---

### 🏋️‍♂️ Training Data Distribution Blueprint
If you wish to pass this source data into a convolutional neural framework or build custom tensor operations locally using `train_model.py`:

| Subset | Purpose | Proportion | Approximate Count |
| :--- | :--- | :--- | :--- |
| **Train Set** | Optimizes network weights and maps patterns | **80%** | ~70,295 images |
| **Validation Set** | Monitors for loss minimization & overfitting | **20%** | ~17,572 images |
| **Test Set** | Out-of-sample benchmarking of inference accuracy | Separate | 33 test instances |

---

## 🚀 Installation & Local Deployment

Follow these exact steps to set up and run the LeafLens AI development environment locally:

### 1. Clone the Repository
```bash
git clone [https://github.com/niteshkumhar/AI-Powered-Plant-Disease-Detection-System-From-Leaf-Images.git](https://github.com/niteshkumhar/AI-Powered-Plant-Disease-Detection-System-From-Leaf-Images.git)
cd Plant-Disease-App-Demo
```
### 2. Configure Your Virtual Environment

```bash
## Create the isolated runtime environment
python -m venv venv
```
```bash
## Activate the environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1
```
### 3. Install System Requirements
```bash
pip install -r requirements.txt
```
### 4. Setup Environment Secrets (.env)
```bash
SECRET_KEY=your_super_secret_session_key
GEMINI_API=your_google_gemini_api_key
MAIL_USERNAME=your_gmail_address@gmail.com
MAIL_PASSWORD=your_app_specific_password
```
### 5. Launch the Application
```bash
python app.py
```
---

## 🔒 Advanced Production-Grade Features Implemented
Intelligent Bounding Motion Layer: The floating interface (Leafliy) features dynamic multi-quadrant orientation switching. It tracks real-time screen coordinate bounds to prevent element clipping near viewport boundaries.

Volatile Session Security Gate: Integrated explicit temporary session handlers (remember=False) tied to strict inactive session lifetimes (PERMANENT_SESSION_LIFETIME = 5m) ensuring robust protection on shared administration hardware.

Dual-Layer Deep Validation: Features rigid input file validation structures filtering non-foliage artifacts out of the pipeline immediately prior to executing cloud API processes.

---

## 👥 Project Developer
Nitesh Kumhar - Sole Systems Architect & Core Developer(AI/ML Developer )
