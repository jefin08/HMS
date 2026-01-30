import os
import django
import sys

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hms_core.settings')
django.setup()

from hospital.models import Doctor, Department

print(f"Total Departments: {Department.objects.count()}")
for dept in Department.objects.all():
    print(f"Dept: {dept.name} (ID: {dept.department_id})")

print("\nDoctors:")
for doc in Doctor.objects.select_related('department').all():
    dept_name = doc.department.name if doc.department else "None"
    print(f"Dr. {doc.full_name} - Dept: {dept_name} (Specialization: {doc.specialization})")
