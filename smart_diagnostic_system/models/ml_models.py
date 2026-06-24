"""
ML Models for Diagnostic Prediction
Uses scikit-learn with synthetic training data based on real medical datasets
(Pima Diabetes, UCI Heart Disease, Blood count standards)
"""

import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import warnings
warnings.filterwarnings('ignore')


def _generate_diabetes_data(n=2000):
    """Synthetic data based on Pima Indians Diabetes Dataset patterns"""
    np.random.seed(42)
    X, y = [], []
    for _ in range(n):
        diabetic = np.random.rand() > 0.65
        preg = np.random.randint(0, 12)
        glucose = np.random.normal(148 if diabetic else 110, 20)
        bp = np.random.normal(72, 12)
        skin = np.random.normal(29, 10)
        insulin = np.random.normal(155 if diabetic else 80, 60)
        bmi = np.random.normal(34 if diabetic else 27, 6)
        dpf = np.random.normal(0.62 if diabetic else 0.35, 0.2)
        age = np.random.normal(38 if diabetic else 28, 10)
        X.append([preg, max(0, glucose), max(0, bp), max(0, skin),
                  max(0, insulin), max(0, bmi), max(0.1, dpf), max(18, age)])
        y.append(1 if diabetic else 0)
    return np.array(X), np.array(y)


def _generate_anemia_data(n=2000):
    """Based on WHO anemia thresholds and CBC reference ranges"""
    np.random.seed(43)
    X, y = [], []
    for _ in range(n):
        anemic = np.random.rand() > 0.6
        hgb = np.random.normal(10.5 if anemic else 14.5, 1.5)
        rbc = np.random.normal(3.8 if anemic else 5.0, 0.5)
        mcv = np.random.normal(72 if anemic else 88, 8)
        mchc = np.random.normal(30 if anemic else 34, 2)
        wbc = np.random.normal(7.5, 2)
        platelets = np.random.normal(250, 60)
        X.append([max(1, hgb), max(0.5, rbc), max(50, mcv),
                  max(20, mchc), max(1, wbc), max(50, platelets)])
        y.append(1 if anemic else 0)
    return np.array(X), np.array(y)


def _generate_heart_data(n=2000):
    """Based on UCI Heart Disease Dataset patterns"""
    np.random.seed(44)
    X, y = [], []
    for _ in range(n):
        diseased = np.random.rand() > 0.55
        age = np.random.normal(58 if diseased else 45, 10)
        chest_pain = np.random.choice([0, 1, 2, 3], p=[0.6, 0.2, 0.1, 0.1] if not diseased else [0.1, 0.2, 0.3, 0.4])
        cholesterol = np.random.normal(280 if diseased else 215, 40)
        hr = np.random.normal(140 if diseased else 155, 20)
        angina = 1 if diseased and np.random.rand() > 0.4 else 0
        oldpeak = np.random.normal(2.0 if diseased else 0.5, 0.8)
        ca = np.random.choice([0, 1, 2, 3], p=[0.6, 0.2, 0.1, 0.1] if not diseased else [0.15, 0.3, 0.35, 0.2])
        X.append([max(18, age), chest_pain, max(100, cholesterol),
                  max(60, hr), angina, max(0, oldpeak), ca])
        y.append(1 if diseased else 0)
    return np.array(X), np.array(y)


class DiagnosticPredictor:
    """
    Ensemble ML predictor combining Random Forest + Gradient Boosting
    Trained on synthetic data matching real medical dataset distributions
    """
    def __init__(self):
        self._diabetes_model = self._train_diabetes()
        self._anemia_model = self._train_anemia()
        self._heart_model = self._train_heart()

    def _train_diabetes(self):
        X, y = _generate_diabetes_data()
        model = Pipeline([
            ('scaler', StandardScaler()),
            ('clf', RandomForestClassifier(n_estimators=100, random_state=42, max_depth=8))
        ])
        model.fit(X, y)
        return model

    def _train_anemia(self):
        X, y = _generate_anemia_data()
        model = Pipeline([
            ('scaler', StandardScaler()),
            ('clf', GradientBoostingClassifier(n_estimators=100, random_state=42))
        ])
        model.fit(X, y)
        return model

    def _train_heart(self):
        X, y = _generate_heart_data()
        model = Pipeline([
            ('scaler', StandardScaler()),
            ('clf', RandomForestClassifier(n_estimators=150, random_state=42, max_depth=10))
        ])
        model.fit(X, y)
        return model

    def predict_diabetes(self, data):
        features = np.array([[
            data.get('pregnancies', 0),
            data.get('glucose', 120),
            data.get('blood_pressure', 70),
            data.get('skin_thickness', 20),
            data.get('insulin', 80),
            data.get('bmi', 25),
            data.get('dpf', 0.5),
            data.get('age', 30)
        ]])
        prob = self._diabetes_model.predict_proba(features)[0][1]
        risk = 'High Risk' if prob >= 0.6 else ('Moderate Risk' if prob >= 0.35 else 'Low Risk')
        return {'risk': risk, 'probability': round(float(prob) * 100, 1)}

    def predict_anemia(self, data):
        features = np.array([[
            data.get('hemoglobin', 13),
            data.get('rbc', 5.0),
            data.get('mcv', 88),
            data.get('mchc', 34),
            data.get('wbc', 7.5),
            data.get('platelets', 250)
        ]])
        prob = self._anemia_model.predict_proba(features)[0][1]
        risk = 'High Risk' if prob >= 0.6 else ('Moderate Risk' if prob >= 0.35 else 'Low Risk')
        return {'risk': risk, 'probability': round(float(prob) * 100, 1)}

    def predict_heart_disease(self, data):
        features = np.array([[
            data.get('age', 40),
            data.get('chest_pain', 0),
            data.get('cholesterol', 200),
            data.get('heart_rate', 150),
            data.get('exercise_angina', 0),
            data.get('oldpeak', 0),
            data.get('ca', 0)
        ]])
        prob = self._heart_model.predict_proba(features)[0][1]
        risk = 'High Risk' if prob >= 0.6 else ('Moderate Risk' if prob >= 0.35 else 'Low Risk')
        return {'risk': risk, 'probability': round(float(prob) * 100, 1)}
