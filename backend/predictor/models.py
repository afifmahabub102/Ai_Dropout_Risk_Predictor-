from django.db import models


class PredictionRecord(models.Model):

    student_name = models.CharField(max_length=100, blank=True)

    predicted_risk = models.CharField(max_length=20)

    confidence = models.FloatField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_name or 'Student'} - {self.predicted_risk}"


# ============================================================
# CONTACT MESSAGE
# ============================================================


class ContactMessage(models.Model):

    name = models.CharField(max_length=100)

    email = models.EmailField()

    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.email}"
