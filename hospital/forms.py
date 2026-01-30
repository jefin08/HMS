from django import forms
from .models import User, Doctor, Department, Prescription, LabRequest, Appointment, DoctorLeave, DoctorSchedule, Patient, LabTechnician, Staff, Admin

class LabTechnicianForm(forms.ModelForm):
    class Meta:
        model = LabTechnician
        fields = ['full_name', 'phone']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['full_name', 'gender', 'age', 'dob', 'phone', 'address', 'is_emergency']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')], attrs={'class': 'form-select'}),
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
            'dob': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_emergency': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    class Meta:
        model = User
        fields = ['email', 'password', 'status'] # role_type is handled manually consistently
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['full_name', 'specialization', 'phone', 'department', 'schedule_details', 'slot_duration', 'is_emergency_doctor']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'schedule_details': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '{"mon": "09:00-17:00"}'}),
            'slot_duration': forms.NumberInput(attrs={'class': 'form-control', 'min': '5', 'step': '5'}),
            'is_emergency_doctor': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['patient', 'medicine_name', 'dosage', 'frequency', 'duration', 'instructions']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'medicine_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Amoxicillin'}),
            'dosage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 500mg'}),
            'frequency': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Twice daily'}),
            'duration': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 5 days'}),
            'instructions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class LabRequestForm(forms.ModelForm):
    class Meta:
        model = LabRequest
        fields = ['patient', 'test_name', 'priority']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'test_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. CBC, X-Ray'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
        }

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['department', 'doctor', 'appointment_date', 'appointment_time', 'reason']
        widgets = {
            'department': forms.Select(attrs={'class': 'form-select', 'id': 'id_department'}),
            'doctor': forms.Select(attrs={'class': 'form-select', 'id': 'id_doctor'}),
            'appointment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'appointment_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Briefly describe your symptoms...'}),
        }
class DoctorLeaveForm(forms.ModelForm):
    class Meta:
        model = DoctorLeave
        fields = ['leave_date', 'reason']
        widgets = {
            'leave_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class AdminDoctorLeaveForm(forms.ModelForm):
    class Meta:
        model = DoctorLeave
        fields = ['doctor', 'leave_date', 'reason', 'status']
        widgets = {
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'leave_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

class DoctorScheduleForm(forms.ModelForm):
    class Meta:
        model = DoctorSchedule
        fields = ['day_of_week', 'start_time', 'end_time', 'is_active']
        widgets = {
            'day_of_week': forms.Select(attrs={'class': 'form-select'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }

class StaffForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = ['full_name', 'designation', 'phone']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'designation': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }

class AdminForm(forms.ModelForm):
    class Meta:
        model = Admin
        fields = ['full_name']
        widgets = {
             'full_name': forms.TextInput(attrs={'class': 'form-control'}),
        }
