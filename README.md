# LeafLens AI 🌿 — Automated Local Crop Diagnostics & Analytics Platform

LeafLens AI is an advanced, desktop-optimized agricultural software ecosystem designed to provide automated crop diagnostics and intelligent remediation consultation. Built entirely from scratch as a solo project, the system handles end-to-end vision processing, interactive local relational chat history, and robust inline validation guardrails entirely within a local loopback environment.

---

## 📸 Production Interface & Visual Insights

### 1. Unified Diagnostic Analytics Engine
![Main Dashboard UI](static/images/readme/dashboard_mockup.png)
*The central hub features local multi-modal image upload zones, a real-time statistical distribution of previous crop health evaluations tracked via Chart.js, and a historical comparison interface.*

### 2. Inline Semantic Validation (Face & Object Rejection Gate)
![Validation Error UI](static/images/readme/validation_error_mockup.png)
*Contextual error handling directly at the UI element layer. If a user uploads out-of-distribution images (e.g., human faces, vehicles), the system automatically triggers a short-circuit exception handler, displaying a targeted alert directly under the button without making false-positive database writes.*

### 3. "The Architect" Contextual Chatbot
![Chat Assistant UI](static/images/readme/chatbot_mockup.png)
*An interactive panel anchored to the right viewport. The chatbot cross-references your active session's local database history to answer ongoing management queries dynamically.*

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

### 🏋️‍♂️ Training Data Distribution Blueprint
If you wish to pass this source data into a convolutional neural framework or build custom tensor operations locally using `train_model.py`:

| Subset | Purpose | Proportion | Approximate Count |
| :--- | :--- | :--- | :--- |
| **Train Set** | Optimizes network weights and maps patterns | **80%** | ~70,295 images |
| **Validation Set** | Monitors for loss minimization & overfitting | **20%** | ~17,572 images |
| **Test Set** | Out-of-sample benchmarking of inference accuracy | Separate | 33 test instances |



### ⚙️ Local Data Preprocessing Workflow
To standardize arbitrary inputs to match the operational dimensions expected by complex vision pipelines, employ this structural Python preprocessing script before training:

```python
import numpy as np
from PIL import Image

def preprocess_target_image(image_path, target_size=(224, 224)):
    """
    Normalizes local input arrays to standardize feature dimensions
    """
    # 1. Load image and scale to fixed geometric boundaries
    img = Image.open(image_path).resize(target_size)
    
    # 2. Convert raw matrix into float tensor arrays
    img_array = np.array(img, dtype=np.float32)
    
    # 3. Scale pixel matrices from [0-255] down to absolute values [0.0 - 1.0]
    normalized_array = img_array / 255.0
    
    # 4. Expand dimensions to introduce batch sequencing channels
    processed_tensor = np.expand_dims(normalized_array, axis=0)
    return processed_tensor
```
