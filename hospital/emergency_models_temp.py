from django.db import models
from .models import User, Department, Doctor, Patient, Appointment

class EmergencyCase(models.Model):
    TRIAGE_CHOICES = [
        ('Red', 'Red (Immediate)'),
        ('Orange', 'Orange (Very Urgent)'),
        ('Yellow', 'Yellow (Urgent)'),
        ('Green', 'Green (Standard)'),
        ('Blue', 'Blue (Non-Urgent)')
    ]
    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('Admitted', 'Admitted'),
        ('Discharged', 'Discharged'),
        ('Deceased', 'Deceased')
    ]

    case_id = models.AutoField(primary_key=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, blank=True)
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, null=True, blank=True) 
    
    triage_level = models.CharField(max_length=20, choices=TRIAGE_CHOICES, default='Red')
    chief_complaint = models.TextField()
    
    # Vitals
    vitals_bp = models.CharField(max_length=20, blank=True, null=True) 
    vitals_hr = models.CharField(max_length=10, blank=True, null=True) 
    vitals_temp = models.CharField(max_length=10, blank=True, null=True) 
    vitals_spo2 = models.CharField(max_length=10, blank=True, null=True) 
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Open')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Emergency #{self.case_id} - {self.patient.full_name}"
