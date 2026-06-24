# 🏥 AI-Based Smart Diagnostic Prediction and Report Management System

## Tech Stack
- **Backend**: Python Flask
- **ML Engine**: Scikit-learn (Random Forest + Gradient Boosting)
- **GenAI Engine**: Custom rule-based NLG (no API key needed)
- **Database**: SQLite (development) → MySQL (production)
- **PDF**: ReportLab
- **Frontend**: HTML5 + CSS3 + FontAwesome

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the application
```bash
python app.py
```

### 3. Open browser
```
http://localhost:5000
```

---

## 🔑 Default Admin Login
- **Email**: admin@diagnostic.com
- **Password**: admin123

---

## 📁 Project Structure
```
smart_diagnostic_system/
├── app.py                    # Main Flask application
├── requirements.txt
├── diagnostic.db             # SQLite DB (auto-created)
├── models/
│   └── ml_models.py          # ML prediction engine (Diabetes, Anemia, Heart)
├── utils/
│   ├── genai_engine.py       # GenAI: summaries, chatbot, suggestions
│   └── report_generator.py   # PDF report generator
├── templates/
│   ├── base.html             # Base layout with chatbot widget
│   ├── index.html            # Landing page
│   ├── login.html
│   ├── register.html
│   ├── admin_dashboard.html  # Admin: manage tests, upload reports, view patients
│   ├── patient_dashboard.html
│   ├── upload_labs.html      # Patient lab submission form
│   ├── view_report.html      # Detailed report with AI summary
│   └── all_reports.html
└── static/
    └── uploads/              # Generated PDF reports stored here
```

---

## 🤖 AI Features

### 1. Machine Learning Predictions
- **Diabetes Risk**: Random Forest on Pima Indians dataset patterns
- **Anemia Detection**: Gradient Boosting on CBC reference data
- **Heart Disease Risk**: Random Forest on UCI Heart Disease patterns

### 2. GenAI Report Generation
- Contextual natural language diagnostic summaries
- Risk-specific clinical recommendations
- Smart health suggestions based on all lab values

### 3. Health Chatbot
- Answers questions about diabetes, anemia, heart disease
- Provides lab normal ranges
- Diet and exercise recommendations

---

## 🗄️ Switch to MySQL (Production)

In `app.py`, replace:
```python
DB_PATH = 'diagnostic.db'
conn = sqlite3.connect(DB_PATH)
```

With MySQL connection using PyMySQL:
```python
import pymysql
conn = pymysql.connect(
    host='localhost',
    user='root',
    password='your_password',
    database='diagnostic_db',
    cursorclass=pymysql.cursors.DictCursor
)
```

---

## ⚕️ Medical Disclaimer
This system is for educational/informational purposes only.
It does NOT replace professional medical advice, diagnosis, or treatment.
