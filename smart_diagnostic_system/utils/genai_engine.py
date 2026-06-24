"""
GenAI Smart Diagnostic Engine
Rule-based Natural Language Generation for:
1. Diagnostic report summaries
2. Health chatbot responses
3. Smart suggestions based on lab values
No external API required - fully self-contained
"""

import re
from datetime import datetime


class SmartDiagnosticAI:
    """
    A GenAI-style engine that generates intelligent, contextual health insights
    using medical knowledge rules and natural language templates.
    """

    # ─── SUMMARY GENERATION ─────────────────────────────
    def generate_summary(self, data, diabetes, anemia, heart):
        name = data.get('patient_name', 'the patient')
        age = data.get('age', 'unknown age')
        gender = data.get('gender', 'Unknown')

        parts = [f"📋 AI Diagnostic Summary for {name} ({gender}, Age {age})\n"]
        parts.append(f"Report generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}\n")
        parts.append("─" * 50)

        # Diabetes insight
        d_risk = diabetes['risk']
        d_prob = diabetes['probability']
        glucose = data.get('glucose', 0)
        bmi = data.get('bmi', 0)

        if d_risk == 'High Risk':
            parts.append(f"\n🔴 DIABETES ASSESSMENT — High Risk ({d_prob}%)")
            parts.append(f"The patient's glucose level of {glucose} mg/dL is significantly elevated, combined with a BMI of {bmi}, suggesting strong insulin resistance. Immediate clinical evaluation is recommended.")
            if data.get('pregnancies', 0) > 3:
                parts.append("Multiple pregnancies history is a contributing risk factor for gestational diabetes complications.")
        elif d_risk == 'Moderate Risk':
            parts.append(f"\n🟡 DIABETES ASSESSMENT — Moderate Risk ({d_prob}%)")
            parts.append(f"Glucose level ({glucose} mg/dL) and metabolic indicators place this patient in a pre-diabetic range. Lifestyle modifications including dietary changes and regular exercise are strongly advised.")
        else:
            parts.append(f"\n🟢 DIABETES ASSESSMENT — Low Risk ({d_prob}%)")
            parts.append(f"Metabolic indicators are within normal range. Glucose at {glucose} mg/dL is acceptable. Maintain healthy lifestyle habits.")

        # Anemia insight
        a_risk = anemia['risk']
        a_prob = anemia['probability']
        hgb = data.get('hemoglobin', 0)
        mcv = data.get('mcv', 0)

        if a_risk == 'High Risk':
            parts.append(f"\n🔴 ANEMIA ASSESSMENT — High Risk ({a_prob}%)")
            parts.append(f"Hemoglobin at {hgb} g/dL is critically low. ")
            if mcv < 80:
                parts.append("The low MCV suggests Microcytic Anemia, possibly Iron Deficiency Anemia. Iron supplementation and dietary iron intake should be evaluated.")
            elif mcv > 100:
                parts.append("Elevated MCV points toward Macrocytic/Megaloblastic Anemia, possibly B12 or folate deficiency.")
            else:
                parts.append("Normal MCV with low hemoglobin may suggest Normocytic Anemia — further testing for chronic disease or hemolysis is recommended.")
        elif a_risk == 'Moderate Risk':
            parts.append(f"\n🟡 ANEMIA ASSESSMENT — Moderate Risk ({a_prob}%)")
            parts.append(f"Hemoglobin ({hgb} g/dL) is below optimal range. Monitor closely and consider iron studies and B12/folate levels.")
        else:
            parts.append(f"\n🟢 ANEMIA ASSESSMENT — Low Risk ({a_prob}%)")
            parts.append(f"Blood count parameters are within normal range. Hemoglobin at {hgb} g/dL is satisfactory.")

        # Heart insight
        h_risk = heart['risk']
        h_prob = heart['probability']
        chol = data.get('cholesterol', 0)
        cp = data.get('chest_pain', 0)
        chest_types = {0: 'typical angina', 1: 'atypical angina', 2: 'non-anginal pain', 3: 'asymptomatic'}

        if h_risk == 'High Risk':
            parts.append(f"\n🔴 HEART DISEASE ASSESSMENT — High Risk ({h_prob}%)")
            parts.append(f"Multiple cardiovascular risk factors detected. Cholesterol at {chol} mg/dL is elevated. ")
            parts.append(f"Chest pain type: {chest_types.get(cp, 'unknown')}. ")
            if data.get('exercise_angina') == 1:
                parts.append("Exercise-induced angina is a significant warning indicator. ")
            parts.append("Cardiology consultation and ECG are urgently recommended.")
        elif h_risk == 'Moderate Risk':
            parts.append(f"\n🟡 HEART DISEASE ASSESSMENT — Moderate Risk ({h_prob}%)")
            parts.append(f"Cholesterol levels ({chol} mg/dL) and other indicators suggest moderate cardiovascular risk. Blood pressure monitoring and stress test may be beneficial.")
        else:
            parts.append(f"\n🟢 HEART DISEASE ASSESSMENT — Low Risk ({h_prob}%)")
            parts.append(f"Cardiovascular parameters are largely within acceptable range. Continue preventive care and annual checkups.")

        # Smart suggestions
        parts.append("\n" + "─" * 50)
        parts.append("\n💡 SMART HEALTH SUGGESTIONS:")
        suggestions = self._get_suggestions(data, diabetes, anemia, heart)
        for i, s in enumerate(suggestions, 1):
            parts.append(f"{i}. {s}")

        parts.append("\n⚠️ DISCLAIMER: This AI-generated report is for informational purposes only. Please consult a qualified medical professional for diagnosis and treatment.")
        return "\n".join(parts)

    def _get_suggestions(self, data, diabetes, anemia, heart):
        suggestions = []
        bmi = data.get('bmi', 25)
        glucose = data.get('glucose', 100)
        hgb = data.get('hemoglobin', 14)
        chol = data.get('cholesterol', 200)

        if bmi > 30:
            suggestions.append("🥗 Adopt a calorie-controlled diet rich in vegetables and lean proteins. Target a 5-10% body weight reduction.")
        if glucose > 126:
            suggestions.append("🍬 Limit refined sugars and carbohydrates. Monitor blood sugar daily and consider consulting an endocrinologist.")
        if hgb < 12:
            suggestions.append("🥩 Increase iron-rich foods: red meat, spinach, lentils, fortified cereals. Consider iron supplementation after doctor's advice.")
        if chol > 240:
            suggestions.append("🫀 Follow a heart-healthy diet low in saturated fats. Include omega-3 rich foods like salmon and walnuts.")
        if diabetes['risk'] in ['High Risk', 'Moderate Risk']:
            suggestions.append("🏃 Exercise regularly — at least 30 minutes of moderate activity 5 days/week to improve insulin sensitivity.")
        if heart['risk'] in ['High Risk', 'Moderate Risk']:
            suggestions.append("🚭 Avoid smoking and limit alcohol. Both significantly increase cardiovascular risk.")
        if data.get('age', 30) > 50:
            suggestions.append("🩺 Schedule annual health screenings including HbA1c, lipid panel, and ECG.")
        if not suggestions:
            suggestions.append("✅ Your indicators are in acceptable range. Maintain a balanced diet and active lifestyle.")
            suggestions.append("💧 Stay well-hydrated (8+ glasses of water daily) and get 7-9 hours of sleep.")
        suggestions.append("📅 Follow up with your healthcare provider within 3 months for re-evaluation.")
        return suggestions

    # ─── CHATBOT ────────────────────────────────────────
    def chat_response(self, message):
        msg = message.lower().strip()

        responses = {
            r'diabetes|blood sugar|glucose': self._diabetes_info(),
            r'anemia|hemoglobin|iron': self._anemia_info(),
            r'heart|cholesterol|cardiac|chest pain': self._heart_info(),
            r'bmi|weight|obesity': "BMI (Body Mass Index) measures body fat based on height and weight. A healthy BMI is 18.5–24.9. BMI 25–29.9 is overweight; 30+ is obese. Excess weight increases risk of diabetes, heart disease, and joint problems. 🏋️",
            r'normal range|reference|what is normal': self._normal_ranges(),
            r'report|download|pdf': "You can download your diagnostic report as a PDF from your dashboard. Click the 'Download Report' button next to any completed report. 📄",
            r'hello|hi|hey|good morning|good evening': "Hello! 👋 I'm your Smart Health Assistant. I can answer questions about diabetes, anemia, heart disease, lab values, or your diagnostic results. What would you like to know?",
            r'thank|thanks': "You're welcome! Stay healthy and don't hesitate to ask if you need more information. 😊",
            r'diet|food|eat|nutrition': "🥗 A balanced diet includes: lean proteins, whole grains, colorful vegetables, healthy fats (olive oil, nuts), and plenty of water. Limit processed foods, added sugars, and saturated fats.",
            r'exercise|workout|physical activity': "🏃 Regular physical activity (150 min/week of moderate exercise) reduces risk of diabetes by 58%, heart disease by 35%, and improves mental health. Start with walking, swimming, or cycling.",
            r'wbc|white blood|infection': "WBC (White Blood Cells) count: Normal range is 4.5–11.0 × 10³/μL. High WBC may indicate infection or inflammation. Low WBC can suggest immune system issues or bone marrow problems.",
            r'platelet': "Platelets normal range: 150,000–400,000/μL. Low platelets (thrombocytopenia) can cause bleeding issues. High platelets may increase clotting risk. Always confirm with a doctor.",
        }

        for pattern, response in responses.items():
            if re.search(pattern, msg):
                return response

        return ("🤖 I'm your AI Health Assistant. I can help with questions about:\n"
                "• Diabetes & blood sugar\n• Anemia & hemoglobin\n• Heart disease\n"
                "• Lab test normal ranges\n• Diet & exercise tips\n\nPlease ask a specific health question!")

    def _diabetes_info(self):
        return ("🍬 **Diabetes Information**\n\n"
                "Diabetes is a condition where blood glucose levels are too high.\n\n"
                "**Types:**\n• Type 1: Immune system attacks insulin-producing cells\n"
                "• Type 2: Body doesn't use insulin properly (most common)\n"
                "• Gestational: During pregnancy\n\n"
                "**Warning Signs:** Frequent urination, excessive thirst, fatigue, blurred vision\n\n"
                "**Key Tests:** Fasting glucose (normal: <100 mg/dL), HbA1c (normal: <5.7%)\n\n"
                "**Prevention:** Healthy weight, regular exercise, balanced diet 🥗")

    def _anemia_info(self):
        return ("🩸 **Anemia Information**\n\n"
                "Anemia occurs when you don't have enough healthy red blood cells to carry oxygen.\n\n"
                "**Common Types:**\n• Iron Deficiency (most common)\n• B12/Folate Deficiency\n"
                "• Chronic Disease Anemia\n• Hemolytic Anemia\n\n"
                "**Symptoms:** Fatigue, weakness, pale skin, shortness of breath, dizziness\n\n"
                "**Normal Hemoglobin:** Men: 13.5–17.5 g/dL | Women: 12.0–15.5 g/dL\n\n"
                "**Treatment:** Depends on type — iron supplements, B12 injections, dietary changes 🥩")

    def _heart_info(self):
        return ("🫀 **Heart Disease Information**\n\n"
                "Cardiovascular disease is the leading cause of death worldwide, but largely preventable.\n\n"
                "**Risk Factors:** High cholesterol (>240 mg/dL), hypertension, smoking, diabetes, obesity\n\n"
                "**Warning Signs:** Chest pain, shortness of breath, irregular heartbeat, fatigue\n\n"
                "**Key Tests:** Lipid panel, ECG, stress test, echocardiogram\n\n"
                "**Prevention:** 🚭 No smoking | 🏃 Exercise | 🥗 Heart-healthy diet | 💊 Manage BP & cholesterol")

    def _normal_ranges(self):
        return ("📊 **Common Lab Normal Ranges**\n\n"
                "**Blood Sugar:**\n• Fasting: 70–100 mg/dL\n• Post-meal: <140 mg/dL\n• HbA1c: <5.7%\n\n"
                "**CBC:**\n• Hemoglobin: 12–17.5 g/dL\n• WBC: 4.5–11.0 × 10³/μL\n"
                "• Platelets: 150–400 × 10³/μL\n• RBC: 4.5–5.5 × 10⁶/μL\n\n"
                "**Lipids:**\n• Total Cholesterol: <200 mg/dL\n• LDL: <100 mg/dL\n• HDL: >60 mg/dL\n\n"
                "**BMI:** Normal: 18.5–24.9 | Overweight: 25–29.9 | Obese: 30+")
