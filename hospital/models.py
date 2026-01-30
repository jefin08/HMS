from django.db import models

# 1. Authentication & Users
class User(models.Model):
    # Defining roles as choices for better validation in Django Admin
    ROLE_CHOICES = [
        ('Doctor', 'Doctor'),
        ('Patient', 'Patient'),
        ('Lab Technician', 'Lab Technician'),
        ('Admin', 'Admin'),
        ('Staff', 'Staff'),
    ]
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
    ]

    user_id = models.AutoField(primary_key=True)
    role_type = models.CharField(max_length=50, choices=ROLE_CHOICES)
    email = models.EmailField(max_length=100, unique=True)
    password = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')

    def __str__(self):
        return f"{self.email} ({self.role_type})"

# 2. Departments
class Department(models.Model):
    department_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

# 3. Profiles (Linked to Users)
class Doctor(models.Model):
    doctor_id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    full_name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)

    schedule_details = models.JSONField(blank=True, null=True)  # Requires MySQL 5.7+
    slot_duration = models.IntegerField(default=30, help_text="Duration of a single appointment in minutes")
    is_emergency_doctor = models.BooleanField(default=False, help_text="Can be scheduled on Sundays/Holidays")

    def __str__(self):
        return f"Dr. {self.full_name}"

class Patient(models.Model):
    patient_id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)
    dob = models.DateField(blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    is_emergency = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name

class Staff(models.Model):
    staff_id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=100)
    designation = models.CharField(max_length=50, blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    status = models.CharField(max_length=20, choices=User.STATUS_CHOICES, default='Active')

    def __str__(self):
        return f"{self.full_name} ({self.designation})"

class LabTechnician(models.Model):
    lab_tech_id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return self.full_name

class Admin(models.Model):
    admin_id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=100)

    def __str__(self):
        return self.full_name

# 4. Core Hospital Operations
class Appointment(models.Model):
    PRIORITY_CHOICES = [('Normal', 'Normal'), ('Urgent', 'Urgent')]
    STATUS_CHOICES = [
        ('Scheduled', 'Scheduled'),
        ('Checked In', 'Checked In'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled')
    ]

    appointment_id = models.AutoField(primary_key=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    reason = models.TextField(blank=True, null=True)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='Normal')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Scheduled')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Appt #{self.appointment_id} - {self.patient}"

class Prescription(models.Model):
    prescription_id = models.AutoField(primary_key=True)
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, null=True, blank=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, null=True, blank=True)
    medicine_name = models.CharField(max_length=150, blank=True, null=True)
    dosage = models.CharField(max_length=50, blank=True, null=True)
    frequency = models.CharField(max_length=50, blank=True, null=True)
    duration = models.CharField(max_length=50, blank=True, null=True)
    instructions = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

# 5. Lab Module
class LabRequest(models.Model):
    STATUS_CHOICES = [('Pending', 'Pending'), ('Processing', 'Processing'), ('Completed', 'Completed')]
    PRIORITY_CHOICES = [('Normal', 'Normal'), ('Urgent', 'Urgent')]

    request_id = models.AutoField(primary_key=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, null=True, blank=True)
    test_name = models.CharField(max_length=150)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='Normal')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    request_date = models.DateTimeField(auto_now_add=True)

class LabResult(models.Model):
    result_id = models.AutoField(primary_key=True)
    request = models.ForeignKey(LabRequest, on_delete=models.CASCADE, null=True, blank=True)
    lab_tech = models.ForeignKey(LabTechnician, on_delete=models.SET_NULL, null=True, blank=True)
    report_file = models.FileField(upload_to='lab_reports/', blank=True, null=True)
    result_value = models.TextField(blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

# 5.5 Emergency Module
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
    primary_concern = models.TextField()
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, null=True, blank=True)
    
    # Vitals
    vitals_bp = models.CharField(max_length=20, blank=True, null=True) 
    vitals_hr = models.CharField(max_length=10, blank=True, null=True) 
    vitals_temp = models.CharField(max_length=10, blank=True, null=True) 
    vitals_spo2 = models.CharField(max_length=10, blank=True, null=True) 
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Open')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Emergency #{self.case_id} - {self.patient.full_name}"

# 6. Billing
class Payment(models.Model):
    STATUS_CHOICES = [('Pending', 'Pending'), ('Paid', 'Paid')]

    payment_id = models.AutoField(primary_key=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    appointment = models.ForeignKey(Appointment, on_delete=models.SET_NULL, null=True, blank=True)
    service_name = models.CharField(max_length=200, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    payment_date = models.DateTimeField(blank=True, null=True)

# 7. History & Logs
class PatientHistory(models.Model):
    history_id = models.AutoField(primary_key=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, null=True, blank=True)
    appointment = models.ForeignKey(Appointment, on_delete=models.SET_NULL, null=True, blank=True)
    diagnosis = models.TextField(blank=True, null=True)
    treatment = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    visit_date = models.DateField(blank=True, null=True)

class LoginHistory(models.Model):
    history_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    login_time = models.DateTimeField(auto_now_add=True)
    ip_address = models.CharField(max_length=50, blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)

# 8. Website Features
class ContactMessage(models.Model):
    message_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(max_length=100, blank=True, null=True)
    subject = models.CharField(max_length=200, blank=True, null=True)
    message = models.TextField(blank=True, null=True)
    received_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

# 9. Scheduling & Leave
class DoctorSchedule(models.Model):
    DAY_CHOICES = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    schedule_id = models.AutoField(primary_key=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='weekly_schedules')
    day_of_week = models.IntegerField(choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.doctor} - {self.get_day_of_week_display()}"

class DoctorLeave(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected')
    ]
    leave_id = models.AutoField(primary_key=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    leave_date = models.DateField()
    reason = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.doctor} Leave: {self.leave_date}"
from django.db import models

# ... (existing imports)

# Add this to the bottom or appropriate section of models.py
class SystemSettings(models.Model):
    hospital_name = models.CharField(max_length=100, default="BetaCMS Hospital")
    contact_email = models.EmailField(default="admin@betacms.com")
    maintenance_mode = models.BooleanField(default=False)
    allow_registration = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        # Singleton pattern: ensure only one instance exists
        if not self.pk and SystemSettings.objects.exists():
            return SystemSettings.objects.first()
        return super(SystemSettings, self).save(*args, **kwargs)

    def __str__(self):
        return "System Configuration"
