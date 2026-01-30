import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hms_core.settings")
django.setup()

from hospital.models import LabRequest, Doctor, Patient, Appointment

print("Checking Database State...")
print(f"Total LabRequests: {LabRequest.objects.count()}")
print(f"Pending LabRequests: {LabRequest.objects.filter(status='Pending').count()}")

print("\n--- Lab Requests ---")
for req in LabRequest.objects.all():
    print(f"ID: {req.request_id}, Test: {req.test_name}, Status: {req.status}, Priority: {req.priority}, Doctor: {req.doctor.full_name if req.doctor else 'None'}")

print("\n--- Check Doctor-Patient Logic ---")
doctors = Doctor.objects.all()
for doc in doctors:
    linked_patients = Patient.objects.filter(appointment__doctor=doc).distinct().count()
    print(f"Doctor: {doc.full_name} has {linked_patients} linked patients via appointments.")
