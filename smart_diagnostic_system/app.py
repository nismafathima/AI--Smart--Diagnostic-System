"""
AI-Based Smart Diagnostic Prediction and Report Management System
Flask Application - Main Entry Point
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_file
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
import json
from datetime import datetime
from models.ml_models import DiagnosticPredictor
from utils.report_generator import generate_pdf_report
from utils.genai_engine import SmartDiagnosticAI

app = Flask(__name__)
app.secret_key = 'smart_diagnostic_secret_2024'
DB_PATH = 'diagnostic.db'

# ─────────────────────────────────────────────
# DATABASE SETUP
# ─────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'patient',
        age INTEGER,
        gender TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')
    # Lab tests table
    c.execute('''CREATE TABLE IF NOT EXISTS lab_tests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        normal_range TEXT,
        unit TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')
    # Patient reports table
    c.execute('''CREATE TABLE IF NOT EXISTS patient_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        patient_name TEXT,
        age INTEGER,
        gender TEXT,
        glucose REAL, blood_pressure REAL, bmi REAL, insulin REAL,
        skin_thickness REAL, pregnancies INTEGER, dpf REAL,
        hemoglobin REAL, wbc REAL, platelets REAL, rbc REAL,
        mcv REAL, mchc REAL,
        chest_pain INTEGER, cholesterol REAL, heart_rate REAL,
        exercise_angina INTEGER, oldpeak REAL, ca INTEGER,
        diabetes_risk TEXT, diabetes_prob REAL,
        anemia_risk TEXT, anemia_prob REAL,
        heart_risk TEXT, heart_prob REAL,
        ai_summary TEXT,
        uploaded_by TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(patient_id) REFERENCES users(id)
    )''')
    # Default admin
    c.execute("SELECT * FROM users WHERE email='admin@diagnostic.com'")
    if not c.fetchone():
        c.execute("INSERT INTO users (name, email, password, role) VALUES (?,?,?,?)",
                  ('Admin', 'admin@diagnostic.com',
                   generate_password_hash('admin123'), 'admin'))
    # Sample lab tests
    c.execute("SELECT COUNT(*) FROM lab_tests")
    if c.fetchone()[0] == 0:
        tests = [
            ('CBC (Complete Blood Count)', 'Measures blood cells', 'WBC: 4.5-11.0, RBC: 4.5-5.5, Hgb: 13.5-17.5', 'cells/μL'),
            ('Blood Sugar (Glucose)', 'Measures blood glucose level', '70-100 mg/dL fasting', 'mg/dL'),
            ('Lipid Panel (Cholesterol)', 'Measures cholesterol levels', '<200 mg/dL total', 'mg/dL'),
            ('HbA1c', 'Average blood sugar over 3 months', '<5.7% Normal, 5.7-6.4% Prediabetes', '%'),
            ('BMI Assessment', 'Body mass index evaluation', '18.5-24.9 Normal', 'kg/m²'),
        ]
        c.executemany("INSERT INTO lab_tests (name,description,normal_range,unit) VALUES (?,?,?,?)", tests)
    conn.commit()
    conn.close()

# ─────────────────────────────────────────────
# AUTH ROUTES
# ─────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        age = request.form.get('age', 0)
        gender = request.form.get('gender', 'Other')
        try:
            conn = get_db()
            conn.execute("INSERT INTO users (name,email,password,age,gender,role) VALUES (?,?,?,?,?,?)",
                         (name, email, password, age, gender, 'patient'))
            conn.commit()
            conn.close()
            return redirect(url_for('login', success='Registration successful!'))
        except sqlite3.IntegrityError:
            return render_template('register.html', error='Email already exists.')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        pw = request.form['password']
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        conn.close()
        if user and check_password_hash(user['password'], pw):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['role'] = user['role']
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('patient_dashboard'))
        return render_template('login.html', error='Invalid credentials.')
    return render_template('login.html', success=request.args.get('success'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ─────────────────────────────────────────────
# ADMIN ROUTES
# ─────────────────────────────────────────────
def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'admin':
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn = get_db()
    patients = conn.execute("SELECT * FROM users WHERE role='patient' ORDER BY created_at DESC").fetchall()
    reports = conn.execute("SELECT * FROM patient_reports ORDER BY created_at DESC LIMIT 10").fetchall()
    tests = conn.execute("SELECT * FROM lab_tests").fetchall()
    stats = {
        'total_patients': conn.execute("SELECT COUNT(*) FROM users WHERE role='patient'").fetchone()[0],
        'total_reports': conn.execute("SELECT COUNT(*) FROM patient_reports").fetchone()[0],
        'high_risk': conn.execute("SELECT COUNT(*) FROM patient_reports WHERE diabetes_risk='High Risk' OR heart_risk='High Risk'").fetchone()[0],
    }
    conn.close()
    return render_template('admin_dashboard.html', patients=patients, reports=reports, tests=tests, stats=stats)

@app.route('/admin/add_test', methods=['POST'])
@admin_required
def add_test():
    conn = get_db()
    conn.execute("INSERT INTO lab_tests (name,description,normal_range,unit) VALUES (?,?,?,?)",
                 (request.form['name'], request.form['description'],
                  request.form['normal_range'], request.form['unit']))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_test/<int:tid>')
@admin_required
def delete_test(tid):
    conn = get_db()
    conn.execute("DELETE FROM lab_tests WHERE id=?", (tid,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/upload_report', methods=['POST'])
@admin_required
def admin_upload_report():
    return process_report(uploaded_by='admin')

@app.route('/admin/view_report/<int:rid>')
@admin_required
def admin_view_report(rid):
    conn = get_db()
    report = conn.execute("SELECT * FROM patient_reports WHERE id=?", (rid,)).fetchone()
    conn.close()
    if not report:
        return redirect(url_for('admin_dashboard'))
    return render_template('view_report.html', report=report, role='admin')

@app.route('/admin/all_reports')
@admin_required
def all_reports():
    conn = get_db()
    reports = conn.execute("SELECT * FROM patient_reports ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template('all_reports.html', reports=reports, role='admin')

# ─────────────────────────────────────────────
# PATIENT ROUTES
# ─────────────────────────────────────────────
def patient_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

@app.route('/patient/dashboard')
@patient_required
def patient_dashboard():
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (session['user_id'],)).fetchone()
    reports = conn.execute("SELECT * FROM patient_reports WHERE patient_id=? ORDER BY created_at DESC",
                           (session['user_id'],)).fetchall()
    conn.close()
    return render_template('patient_dashboard.html', user=user, reports=reports)

@app.route('/patient/upload', methods=['GET', 'POST'])
@patient_required
def patient_upload():
    if request.method == 'POST':
        return process_report(uploaded_by='patient')
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (session['user_id'],)).fetchone()
    conn.close()
    return render_template('upload_labs.html', user=user)

@app.route('/patient/view_report/<int:rid>')
@patient_required
def patient_view_report(rid):
    conn = get_db()
    report = conn.execute("SELECT * FROM patient_reports WHERE id=? AND patient_id=?",
                          (rid, session['user_id'])).fetchone()
    conn.close()
    if not report:
        return redirect(url_for('patient_dashboard'))
    return render_template('view_report.html', report=report, role='patient')

# ─────────────────────────────────────────────
# CORE PREDICTION ENGINE
# ─────────────────────────────────────────────
def process_report(uploaded_by='patient'):
    f = request.form
    predictor = DiagnosticPredictor()
    ai = SmartDiagnosticAI()

    # Collect lab values
    data = {
        'patient_name': f.get('patient_name', session.get('user_name', 'Unknown')),
        'age': int(f.get('age', 30)),
        'gender': f.get('gender', 'Other'),
        'glucose': float(f.get('glucose', 0)),
        'blood_pressure': float(f.get('blood_pressure', 0)),
        'bmi': float(f.get('bmi', 0)),
        'insulin': float(f.get('insulin', 0)),
        'skin_thickness': float(f.get('skin_thickness', 0)),
        'pregnancies': int(f.get('pregnancies', 0)),
        'dpf': float(f.get('dpf', 0.5)),
        'hemoglobin': float(f.get('hemoglobin', 0)),
        'wbc': float(f.get('wbc', 0)),
        'platelets': float(f.get('platelets', 0)),
        'rbc': float(f.get('rbc', 0)),
        'mcv': float(f.get('mcv', 0)),
        'mchc': float(f.get('mchc', 0)),
        'chest_pain': int(f.get('chest_pain', 0)),
        'cholesterol': float(f.get('cholesterol', 0)),
        'heart_rate': float(f.get('heart_rate', 0)),
        'exercise_angina': int(f.get('exercise_angina', 0)),
        'oldpeak': float(f.get('oldpeak', 0)),
        'ca': int(f.get('ca', 0)),
    }

    # Run predictions
    diabetes = predictor.predict_diabetes(data)
    anemia = predictor.predict_anemia(data)
    heart = predictor.predict_heart_disease(data)

    # GenAI summary
    ai_summary = ai.generate_summary(data, diabetes, anemia, heart)

    pid = session.get('user_id') if uploaded_by == 'patient' else f.get('patient_id', None)

    conn = get_db()
    cursor = conn.execute("""INSERT INTO patient_reports
        (patient_id, patient_name, age, gender,
         glucose, blood_pressure, bmi, insulin, skin_thickness, pregnancies, dpf,
         hemoglobin, wbc, platelets, rbc, mcv, mchc,
         chest_pain, cholesterol, heart_rate, exercise_angina, oldpeak, ca,
         diabetes_risk, diabetes_prob, anemia_risk, anemia_prob,
         heart_risk, heart_prob, ai_summary, uploaded_by)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (pid, data['patient_name'], data['age'], data['gender'],
         data['glucose'], data['blood_pressure'], data['bmi'], data['insulin'],
         data['skin_thickness'], data['pregnancies'], data['dpf'],
         data['hemoglobin'], data['wbc'], data['platelets'], data['rbc'],
         data['mcv'], data['mchc'],
         data['chest_pain'], data['cholesterol'], data['heart_rate'],
         data['exercise_angina'], data['oldpeak'], data['ca'],
         diabetes['risk'], diabetes['probability'],
         anemia['risk'], anemia['probability'],
         heart['risk'], heart['probability'],
         ai_summary, uploaded_by))
    report_id = cursor.lastrowid
    conn.commit()
    conn.close()

    if uploaded_by == 'admin':
        return redirect(url_for('admin_view_report', rid=report_id))
    return redirect(url_for('patient_view_report', rid=report_id))

# ─────────────────────────────────────────────
# PDF DOWNLOAD
# ─────────────────────────────────────────────
@app.route('/download_report/<int:rid>')
def download_report(rid):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    if session.get('role') == 'admin':
        report = conn.execute("SELECT * FROM patient_reports WHERE id=?", (rid,)).fetchone()
    else:
        report = conn.execute("SELECT * FROM patient_reports WHERE id=? AND patient_id=?",
                              (rid, session['user_id'])).fetchone()
    conn.close()
    if not report:
        return "Report not found", 404
    pdf_path = generate_pdf_report(dict(report))
    return send_file(pdf_path, as_attachment=True,
                     download_name=f"diagnostic_report_{rid}.pdf",
                     mimetype='application/pdf')

# ─────────────────────────────────────────────
# CHATBOT API
# ─────────────────────────────────────────────
@app.route('/api/chat', methods=['POST'])
def chat():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    data = request.get_json()
    message = data.get('message', '')
    ai = SmartDiagnosticAI()
    response = ai.chat_response(message)
    return jsonify({'response': response})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
