import os
import re
import joblib

import pandas as pd

from django.conf import settings
from django.shortcuts import render
from .models import PredictionRecord, ContactMessage
from django.db.models import Count, Avg
from django.contrib import messages

# ============================================================
# MODEL PATHS
# ============================================================

MODEL_PATH = os.path.join(settings.BASE_DIR, "model", "student_dropout_model.pkl")

MODEL_COLUMNS_PATH = os.path.join(settings.BASE_DIR, "model", "model_columns.pkl")

LABEL_ENCODER_PATH = os.path.join(settings.BASE_DIR, "model", "label_encoder.pkl")


# ============================================================
# LOAD FINAL MODEL ARTIFACT
# ============================================================

model_artifact = joblib.load(MODEL_PATH)

model = model_artifact["model"]

feature_names = model_artifact["feature_names"]

target_encoder = model_artifact["target_encoder"]


# ============================================================
# LOAD PREPROCESSING METADATA
# ============================================================

model_columns = joblib.load(MODEL_COLUMNS_PATH)


# ============================================================
# HOME
# ============================================================


def home(request):
    return render(request, "index.html")


# ============================================================
# ABOUT
# ============================================================


def about(request):
    return render(request, "about.html")


# ============================================================
# DASHBOARD
# ============================================================


def dashboard(request):

    total_predictions = PredictionRecord.objects.count()

    high_risk = PredictionRecord.objects.filter(predicted_risk="High").count()

    medium_risk = PredictionRecord.objects.filter(predicted_risk="Medium").count()

    low_risk = PredictionRecord.objects.filter(predicted_risk="Low").count()

    average_confidence = PredictionRecord.objects.aggregate(average=Avg("confidence"))[
        "average"
    ]

    if average_confidence is None:
        average_confidence = 0

    # --------------------------------------------------------
    # Recent Predictions
    # --------------------------------------------------------

    recent_predictions = PredictionRecord.objects.order_by("-created_at")[:10]

    context = {
        "total_predictions": total_predictions,
        "high_risk": high_risk,
        "medium_risk": medium_risk,
        "low_risk": low_risk,
        "average_confidence": round(average_confidence, 2),
        # Model performance
        "model_name": model_artifact["model_name"],
        "cv_accuracy": model_artifact["cv_accuracy"] * 100,
        "cv_f1": model_artifact["cv_f1"] * 100,
        # Recent predictions
        "recent_predictions": recent_predictions,
    }

    return render(request, "dashboard.html", context)


# ============================================================
# CONTACT
# ============================================================


def contact(request):

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        message = request.POST.get("message", "").strip()

        if not name or not email or not message:

            messages.error(request, "Please complete all fields before sending.")

        else:

            ContactMessage.objects.create(
                name=name,
                email=email,
                message=message,
            )

            messages.success(request, "Your message has been sent successfully.")

    return render(request, "contact.html")


# ============================================================
# PREDICTION
# ============================================================


def predict(request):

    if request.method == "POST":

        try:
            # ----------------------------------------------------
            # 1. Get raw form values
            # ----------------------------------------------------

            attendance = float(request.POST.get("attendance", "").strip())

            current_cgpa = float(request.POST.get("current_cgpa", "").strip())

            previous_gpa = float(request.POST.get("previous_gpa", "").strip())

            failed_courses = int(request.POST.get("failed_courses", "").strip())

            retaken_courses = int(request.POST.get("retaken_courses", "").strip())

            assignment_rate = float(
                request.POST.get("assignment_submission_rate", "").strip()
            )

            quiz_score = float(request.POST.get("quiz_average_score", "").strip())

            midterm_marks = float(request.POST.get("midterm_marks", "").strip())

            final_exam_marks = float(request.POST.get("final_exam_marks", "").strip())

            study_hours = float(request.POST.get("study_hours", "").strip())

            social_media_hours = float(
                request.POST.get("social_media_hours", "").strip()
            )

            scholarship_status = request.POST.get("scholarship_status", "").strip()

            part_time_job = request.POST.get("part_time_job", "").strip()

            tuition_due = float(request.POST.get("tuition_due", "").strip())

            sleep_hours = float(request.POST.get("sleep_hours", "").strip())

            health_issues = request.POST.get("health_issues", "").strip()

            stress_level = float(request.POST.get("stress_level", "").strip())

            internet_availability = request.POST.get(
                "internet_availability", ""
            ).strip()

            family_support = float(request.POST.get("family_support", "").strip())

            # ----------------------------------------------------
            # 2. Basic validation
            # ----------------------------------------------------

            if not scholarship_status:
                raise ValueError("Please select Scholarship Status.")

            if not part_time_job:
                raise ValueError("Please select Part Time Job Status.")

            if not health_issues:
                raise ValueError("Please select Health Issues.")

            if not internet_availability:
                raise ValueError("Please select Internet Availability.")

            # ----------------------------------------------------
            # 3. Range validation
            # ----------------------------------------------------

            if not 0 <= attendance <= 100:
                raise ValueError("Attendance must be between 0 and 100.")

            if not 1 <= stress_level <= 10:
                raise ValueError("Stress Level must be between 1 and 10.")

            if not 1 <= family_support <= 10:
                raise ValueError("Family Support Score must be between 1 and 10.")
            if not 0 <= assignment_rate <= 100:
                raise ValueError(
                    "Assignment Submission Rate must be between 0 and 100."
                )

            if not 0 <= quiz_score <= 100:
                raise ValueError("Quiz Average Score must be between 0 and 100.")

            if not 0 <= midterm_marks <= 100:
                raise ValueError("Midterm Marks must be between 0 and 100.")

            if not 0 <= final_exam_marks <= 100:
                raise ValueError("Final Exam Marks must be between 0 and 100.")

            if current_cgpa < 0:
                raise ValueError("Current CGPA cannot be negative.")

            if previous_gpa < 0:
                raise ValueError("Previous Semester GPA cannot be negative.")

            if failed_courses < 0:
                raise ValueError("Failed Courses cannot be negative.")

            if retaken_courses < 0:
                raise ValueError("Retaken Courses cannot be negative.")

            if study_hours < 0:
                raise ValueError("Study Hours cannot be negative.")

            if social_media_hours < 0:
                raise ValueError("Social Media Hours cannot be negative.")

            if tuition_due < 0:
                raise ValueError("Tuition Fee Due Amount cannot be negative.")

            if sleep_hours < 0:
                raise ValueError("Sleep Hours cannot be negative.")

            # ----------------------------------------------------
            # 4. Create raw DataFrame
            # ----------------------------------------------------

            input_data = pd.DataFrame(
                [
                    {
                        "Attendance %": attendance,
                        "Current CGPA": current_cgpa,
                        "Previous Semester GPA": previous_gpa,
                        "Number Of failed Courses": failed_courses,
                        "Number Of Retaken Courses": retaken_courses,
                        "Assignment Submission Rate": assignment_rate,
                        "Quiz Average Score": quiz_score,
                        "Midterm Marks": midterm_marks,
                        "Final Exam Marks": final_exam_marks,
                        "Average Study Hours per day": study_hours,
                        "Time Spent on Social Media per day": social_media_hours,
                        "Scholarship status (yes or No)": scholarship_status,
                        "Part time job status(yes or No)": part_time_job,
                        "Tuition Fee Due Amount": tuition_due,
                        "Sleep Hours per day": sleep_hours,
                        "Health Issues(yes or No)": health_issues,
                        "Stress Level (1-10)": stress_level,
                        "Internet Availability (Good, Avg, Bad)": internet_availability,
                        "Family Support Score (1-10)": family_support,
                    }
                ]
            )

            # ----------------------------------------------------
            # 5. Percentage preprocessing
            # ----------------------------------------------------

            pct_cols = [
                "Attendance %",
                "Assignment Submission Rate",
                "Quiz Average Score",
                "Midterm Marks",
                "Final Exam Marks",
            ]

            for col in pct_cols:
                input_data[col] = (
                    input_data[col].astype(str).str.rstrip("%").astype(float)
                )

            # ----------------------------------------------------
            # 6. One-Hot Encoding
            # ----------------------------------------------------

            input_encoded = pd.get_dummies(input_data, drop_first=True)

            # ----------------------------------------------------
            # 7. Clean column names
            # ----------------------------------------------------

            input_encoded.columns = [
                re.sub(r"[^\w]", "_", str(col)) for col in input_encoded.columns
            ]

            # ----------------------------------------------------
            # 8. Match training columns
            # ----------------------------------------------------

            input_encoded = input_encoded.reindex(columns=model_columns, fill_value=0)

            # ----------------------------------------------------
            # 9. Prediction
            # ----------------------------------------------------

            prediction_encoded = model.predict(input_encoded)

            # ----------------------------------------------------
            # 10. Decode prediction
            # ----------------------------------------------------

            prediction = target_encoder.inverse_transform(prediction_encoded)[0]

            # ----------------------------------------------------
            # 11. Prediction probabilities
            # ----------------------------------------------------

            probabilities = model.predict_proba(input_encoded)[0]

            probability_data = []

            for class_index, probability in zip(model.classes_, probabilities):

                class_name = target_encoder.inverse_transform([class_index])[0]

                probability_data.append(
                    {
                        "class": class_name,
                        "probability": round(probability * 100, 2),
                    }
                )

            # ----------------------------------------------------
            # Find highest probability
            # ----------------------------------------------------

            highest_probability = max(
                probability_data, key=lambda item: item["probability"]
            )

            highest_class = highest_probability["class"]

            # ----------------------------------------------------
            # AI Confidence Level
            # ----------------------------------------------------

            confidence = highest_probability["probability"]

            if confidence >= 80:
                confidence_level = "High Confidence"
            elif confidence >= 60:
                confidence_level = "Moderate Confidence"
            else:
                confidence_level = "Low Confidence"

            # ----------------------------------------------------
            # Save Prediction Record
            # ----------------------------------------------------

            PredictionRecord.objects.create(
                predicted_risk=prediction,
                confidence=confidence,
            )

            # ----------------------------------------------------
            # 12. Risk Reasons
            # ----------------------------------------------------

            risk_reasons = []

            if attendance < 60:
                risk_reasons.append("Attendance is significantly low.")
            elif attendance < 75:
                risk_reasons.append("Attendance is below the recommended level.")

            if current_cgpa < 2.50:
                risk_reasons.append(
                    "Current CGPA indicates academic performance concerns."
                )

            if previous_gpa < 2.50:
                risk_reasons.append(
                    "Previous semester GPA indicates academic performance concerns."
                )

            if failed_courses >= 2:
                risk_reasons.append("The student has multiple failed courses.")
            elif failed_courses == 1:
                risk_reasons.append("The student has a failed course.")

            if retaken_courses >= 2:
                risk_reasons.append("The student has multiple retaken courses.")

            if assignment_rate < 60:
                risk_reasons.append("Assignment submission rate is low.")

            if quiz_score < 50:
                risk_reasons.append("Quiz performance is relatively low.")

            if midterm_marks < 50:
                risk_reasons.append("Midterm performance is relatively low.")

            if final_exam_marks < 50:
                risk_reasons.append("Final exam performance is relatively low.")

            if study_hours < 2:
                risk_reasons.append("Average study time is low.")

            if social_media_hours >= 6:
                risk_reasons.append(
                    "High social media usage may reduce available study time."
                )

            if tuition_due > 50000:
                risk_reasons.append(
                    "A high tuition fee due amount may create financial pressure."
                )

            if sleep_hours < 5:
                risk_reasons.append("Sleep duration is relatively low.")

            if health_issues == "Yes":
                risk_reasons.append(
                    "Reported health issues may affect academic engagement."
                )

            if stress_level >= 8:
                risk_reasons.append("Stress level is high.")
            elif stress_level >= 6:
                risk_reasons.append("Stress level is moderately high.")

            if internet_availability == "Bad":
                risk_reasons.append(
                    "Poor internet availability may affect academic activities."
                )

            if family_support <= 3:
                risk_reasons.append("Family support score is low.")
            elif family_support <= 5:
                risk_reasons.append("Family support score is relatively low.")

            # ----------------------------------------------------
            # 13. Personalized Recommendations
            # ----------------------------------------------------

            recommendations = []

            if attendance < 75:
                recommendations.append(
                    "Try to improve class attendance and maintain regular participation."
                )

            if current_cgpa < 2.50 or previous_gpa < 2.50:
                recommendations.append(
                    "Follow a structured academic improvement plan and seek help from instructors when needed."
                )

            if failed_courses >= 1:
                recommendations.append(
                    "Focus on clearing failed courses and review difficult subjects regularly."
                )

            if retaken_courses >= 1:
                recommendations.append(
                    "Give additional attention to previously retaken courses and identify the topics causing difficulty."
                )

            if assignment_rate < 75:
                recommendations.append(
                    "Maintain a regular assignment schedule and submit coursework on time."
                )

            if quiz_score < 50 or midterm_marks < 50 or final_exam_marks < 50:
                recommendations.append(
                    "Increase exam preparation through regular revision, practice, and mock assessments."
                )

            if study_hours < 3:
                recommendations.append(
                    "Create a consistent daily study routine and gradually increase focused study time."
                )

            if social_media_hours >= 5:
                recommendations.append(
                    "Reduce unnecessary social media usage and allocate more time to academic activities."
                )

            if tuition_due > 50000:
                recommendations.append(
                    "Discuss tuition-related difficulties with the appropriate university financial support office."
                )

            if sleep_hours < 6:
                recommendations.append(
                    "Maintain a regular sleep schedule and aim for sufficient daily rest."
                )

            if health_issues == "Yes":
                recommendations.append(
                    "Consider seeking appropriate health support so that health-related difficulties do not disrupt academic activities."
                )

            if stress_level >= 6:
                recommendations.append(
                    "Use healthy stress-management strategies and consider seeking appropriate student support when needed."
                )

            if internet_availability == "Bad":
                recommendations.append(
                    "Look for reliable internet access or available university resources for online academic activities."
                )

            if family_support <= 5:
                recommendations.append(
                    "Stay connected with trusted family members, mentors, or university support resources."
                )

            # ----------------------------------------------------
            # 12. Result context
            # ----------------------------------------------------

            context = {
                "prediction": prediction,
                "probabilities": probability_data,
                "highest_class": highest_class,
                "risk_reasons": risk_reasons,
                "recommendations": recommendations,
                "confidence": confidence,
                "confidence_level": confidence_level,
            }

            return render(request, "result.html", context)

        except (ValueError, TypeError) as error:

            context = {"error": str(error)}

            return render(request, "predict.html", context)

    return render(request, "predict.html")
