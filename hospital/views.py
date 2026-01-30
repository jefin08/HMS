from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
import datetime
import re
from datetime import datetime, timedelta
# Ensure we don't import datetime twice or conflicting types
from django.http import JsonResponse
from django.contrib import messages
from .models import User, Doctor, Patient, Appointment, Payment, Staff, LabTechnician, PatientHistory, Prescription, LabResult, LabRequest, EmergencyCase, ContactMessage, DoctorLeave, DoctorSchedule, Admin, SystemSettings
from django.contrib.auth.hashers import check_password, make_password
from django.db.models import Sum
from django.db import models
from .forms import UserForm, DoctorForm, PrescriptionForm, LabRequestForm, AppointmentForm, DoctorLeaveForm, AdminDoctorLeaveForm, DoctorScheduleForm, PatientForm, LabTechnicianForm, StaffForm, AdminForm
from django.template.loader import get_template
from io import BytesIO
from xhtml2pdf import pisa
from django.http import HttpResponse

# --- Public Pages ---
def home(request):
    return render(request, 'index.html')

def maintenance(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    show_home_button = (user_id and role != 'Admin')
    return render(request, 'maintenance.html', {'show_home_button': show_home_button})

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        try:
            user = User.objects.get(email=email)

            # Maintenance Check
            # Removed broad try/except for debugging
            settings = SystemSettings.objects.first()
            p_mode = settings.maintenance_mode if settings else "No Settings Found"
            print(f"DEBUG: Login Attempt - User: {user.email}, Role: {user.role_type}, Maintenance: {p_mode}")
            
            if settings and settings.maintenance_mode and user.role_type != 'Admin':
                print("DEBUG: Blocking Login due to Maintenance")
                return render(request, 'maintenance.html', {'show_home_button': True})

            if check_password(password, user.password):
                # Set session
                request.session['user_id'] = user.user_id
                request.session['role'] = user.role_type
                
                # Redirect
                if user.role_type == 'Admin':
                    return redirect('admin_dashboard')
                elif user.role_type == 'Doctor':
                    return redirect('doctor_dashboard')
                elif user.role_type == 'Patient':
                    return redirect('patient_dashboard')
                elif user.role_type == 'Lab Technician':
                    return redirect('lab_tech_dashboard')
                elif user.role_type in ['Receptionist', 'Staff']:
                    return redirect('reception_dashboard')
                else:
                    return redirect('home')
            else:
                messages.error(request, 'Invalid password.')
        except User.DoesNotExist:
            messages.error(request, 'User not found.')
    return render(request, 'login.html')

def signup_view(request):
    if request.method == 'POST':
        # Check system settings for registration
        settings = SystemSettings.objects.first()
        if settings and not settings.allow_registration:
            messages.error(request, 'New registrations are currently closed by the administrator.')
            return render(request, 'signup.html')

        # Account Info
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        # Personal Info
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        age = request.POST.get('age')
        gender = request.POST.get('gender')
        address = request.POST.get('address')
        
        # Validation
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'signup.html')

        # Password Strength Validation
        if len(password) < 6:
            messages.error(request, 'Password must be at least 6 characters long.')
            return render(request, 'signup.html')
        
        if not re.search(r'[A-Z]', password):
            messages.error(request, 'Password must contain at least one uppercase letter.')
            return render(request, 'signup.html')
            
        if not re.search(r'[a-z]', password):
            messages.error(request, 'Password must contain at least one lowercase letter.')
            return render(request, 'signup.html')
            
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            messages.error(request, 'Password must contain at least one special character.')
            return render(request, 'signup.html')
            
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered. Please login.')
            return redirect('login')
            
        try:
            # Create User
            user = User(
                email=email,
                role_type='Patient',
                status='Active',
                password=make_password(password)
            )
            user.save()
            
            # Create Patient Profile
            patient = Patient(
                user=user,
                full_name=full_name,
                phone=phone,
                age=age,
                gender=gender,
                address=address
            )
            patient.save()
            
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('login')
            
        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")
            return render(request, 'signup.html')
            
    return render(request, 'signup.html')

def logout_view(request):
    request.session.flush()
    messages.success(request, 'Logged out successfully.')
    return redirect('home')

# --- Helper: Get Profile ---
def get_user_profile(user_id, role):
    try:
        user = User.objects.get(user_id=user_id)
        if role == 'Doctor':
            return Doctor.objects.get(user=user)
        elif role == 'Patient':
            return Patient.objects.get(user=user)
        elif role == 'Admin':
            return user 
        elif role == 'Staff':
            return Staff.objects.get(user=user)
    except:
        return None

# --- Dashboards ---

def admin_dashboard(request):
    if not request.session.get('user_id'): return redirect('login')
    revenue = Payment.objects.aggregate(Sum('amount'))['amount__sum'] or 0
    
    try:
        current_user = User.objects.get(user_id=request.session['user_id'])
    except User.DoesNotExist:
        pass

    notifications = EmergencyCase.objects.filter(
        status__in=['Open', 'Admitted'],
        created_at__gte=timezone.now() - timedelta(hours=1)
    ).select_related('patient', 'doctor').order_by('-created_at')

    context = {
        'total_doctors': Doctor.objects.count(),
        'total_patients': Patient.objects.count(),
        'total_appointments': Appointment.objects.count(),
        'total_revenue': int(revenue),
        'doctors': Doctor.objects.select_related('department').all(),
        'notifications': notifications,
    }
    return render(request, 'admin_dashboard.html', context)

def admin_leave_management(request):
    if not request.session.get('user_id'): return redirect('login')
    # Simple check for role validation in a real app
    # role = request.session.get('role')
    # if role != 'Admin': return redirect('login')

    if request.method == 'POST':
        leave_id = request.POST.get('leave_id')
        action = request.POST.get('action')
        
        leave = get_object_or_404(DoctorLeave, pk=leave_id)
        
        if action == 'approve':
            leave.status = 'Approved'
            leave.save()
            
            # --- Cancel Conflicting Appointments ---
            conflicts = Appointment.objects.filter(
                doctor=leave.doctor,
                appointment_date=leave.leave_date,
                status__in=['Scheduled', 'Checked In']
            )
            count = conflicts.count()
            if count > 0:
                conflicts.update(status='Cancelled')
                messages.warning(request, f"Leave approved. {count} conflicting appointments were automatically cancelled.")
            else:
                messages.success(request, "Leave approved successfully.")
                
        elif action == 'reject':
            leave.status = 'Rejected'
            leave.save()
            messages.info(request, "Leave request rejected.")
            
        elif action == 'revoke':
            leave.status = 'Pending'
            # Note: We do NOT restore appointments automatically as they may have been rebooked or patient notified.
            leave.save()
            messages.warning(request, "Leave approval revoked. The request is now Pending. Note: Cancelled appointments remain cancelled.")
            
        return redirect('admin_leave_management')

    # Fetch all leaves
    leaves = DoctorLeave.objects.select_related('doctor').order_by('-created_at')
    
    context = {
        'leaves': leaves,
        'pending_count': leaves.filter(status='Pending').count()
    }
    return render(request, 'admin_leave_management.html', context)

def admin_add_leave(request):
    if not request.session.get('user_id'): return redirect('login')
    
    if request.method == 'POST':
        form = AdminDoctorLeaveForm(request.POST)
        if form.is_valid():
            leave = form.save()
            
            # If manually set to Approved, trigger cancellation
            if leave.status == 'Approved':
                conflicts = Appointment.objects.filter(
                    doctor=leave.doctor,
                    appointment_date=leave.leave_date,
                    status__in=['Scheduled', 'Checked In']
                )
                count = conflicts.count()
                if count > 0:
                    conflicts.update(status='Cancelled')
                    messages.warning(request, f"Leave added and approved. {count} conflicting appointments were cancelled.")
                else:
                    messages.success(request, "Leave added successfully.")
            else:
                messages.success(request, "Leave added successfully.")
            return redirect('admin_leave_management')
    else:
        form = AdminDoctorLeaveForm()
        
    return render(request, 'admin_add_leave.html', {'form': form})

def admin_doctor_schedule_list(request):
    if not request.session.get('user_id'): return redirect('login')
    doctors = Doctor.objects.select_related('department').all()
    return render(request, 'admin_doctor_schedule_list.html', {'doctors': doctors})

def admin_manage_schedule(request, doctor_id):
    if not request.session.get('user_id'): return redirect('login')
    doctor = get_object_or_404(Doctor, doctor_id=doctor_id)
    
    if request.method == 'POST':
        # Handle Add Schedule - Multi Day Support
        days = request.POST.getlist('days')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        is_active = request.POST.get('is_active') == 'on'

        if not days:
            messages.error(request, "Please select at least one day.")
        elif not start_time or not end_time:
             messages.error(request, "Please provide start and end times.")
        else:
            for day in days:
                DoctorSchedule.objects.create(
                    doctor=doctor,
                    day_of_week=int(day),
                    start_time=start_time,
                    end_time=end_time,
                    is_active=is_active
                )
            messages.success(request, f"Schedule slots added for {len(days)} days.")
            return redirect('admin_manage_schedule', doctor_id=doctor.doctor_id)
        
        # If error, re-render with passed data (simplified for now to just re-render empty form)
        form = DoctorScheduleForm(request.POST) # Maintain input values
    else:
        form = DoctorScheduleForm()

    schedules = DoctorSchedule.objects.filter(doctor=doctor).order_by('day_of_week', 'start_time')
    return render(request, 'admin_manage_schedule.html', {'doctor': doctor, 'schedules': schedules, 'form': form})

def delete_schedule_slot(request, schedule_id):
    if not request.session.get('user_id'): return redirect('login')
    slot = get_object_or_404(DoctorSchedule, schedule_id=schedule_id)
    doctor_id = slot.doctor.doctor_id
    slot.delete()
    messages.success(request, "Schedule slot removed.")
    return redirect('admin_manage_schedule', doctor_id=doctor_id)

def doctor_dashboard(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    try:
        doctor = Doctor.objects.get(user_id=user_id)
        
        # Today's Appointments
        today = timezone.now().date()
        today_appointments = Appointment.objects.filter(doctor=doctor, appointment_date=today)
        
        # Total Unique Patients (Appointments + Emergency)
        appt_patients = Patient.objects.filter(appointment__doctor=doctor)
        emerg_patients = Patient.objects.filter(emergencycase__doctor=doctor)
        total_patients_count = (appt_patients | emerg_patients).distinct().count()

        # Pending Reviews (Lab Results not viewed? Or just Pending Appointments? "Pending Reviews typically means Labs/Reports")
        # Let's count Pending Lab Requests for this doctor's patients
        # Assuming doctor wants to know about lab results ready for review? 
        # Or simpler: Appointments with status 'Scheduled' or 'Checked In' might be "Review Queue"?
        # User image says "Pending Reviews". Let's assume Pending Lab Results for now or just generic "Pending Tasks".
        # Let's count: Lab Requests made by this doctor that are 'Completed' (ready for review) OR Appointments 'Checked In' (waiting for doctor)
        
        # Taking "Pending Reviews" as "Checked In" appointments waiting to be seen is a safe operational metric.
        pending_reviews_count = Appointment.objects.filter(doctor=doctor, status='Checked In').count()

        # Fetch recent appointments for the list
        appointments = Appointment.objects.filter(doctor=doctor).select_related('patient').order_by('appointment_date')

        # Notifications (Emergency Cases within last 1 hour)
        notifications = EmergencyCase.objects.filter(
            status__in=['Open', 'Admitted'],
            created_at__gte=timezone.now() - timedelta(hours=1)
        ).select_related('patient').order_by('-created_at')

        context = {
            'doctor': doctor,
            'upcoming_appointments': appointments.filter(status='Scheduled'),
            'today_count': today_appointments.count(), # Corrected logic
            'pending_reviews_count': pending_reviews_count,
            'total_patients_count': total_patients_count,
            'appointments': appointments,
            'notifications': notifications,
        }
        return render(request, 'doctor_dashboard.html', context)
    except Doctor.DoesNotExist:
        messages.error(request, "Doctor profile not found")
        return redirect('login')

def doctor_leave_request(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    try:
        doctor = Doctor.objects.get(user_id=user_id)
        
        if request.method == 'POST':
            form = DoctorLeaveForm(request.POST)
            if form.is_valid():
                leave = form.save(commit=False)
                leave.doctor = doctor
                leave.save()
                messages.success(request, 'Leave request submitted successfully')
                return redirect('doctor_leave_request')
        else:
            form = DoctorLeaveForm()
        
        # Get past leaves
        leaves = DoctorLeave.objects.filter(doctor=doctor).order_by('-leave_date')
            
        context = {
            'doctor': doctor,
            'form': form,
            'leaves': leaves
        }
        return render(request, 'doctor_leave_request.html', context)
        
    except Doctor.DoesNotExist:
        messages.error(request, "Doctor profile not found")
        return redirect('login')

def patient_dashboard(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    try:
        patient = Patient.objects.get(user_id=user_id)
        appointments = Appointment.objects.filter(patient=patient).select_related('doctor__department', 'department').order_by('-appointment_date')
        # Stats
        upcoming_visits_count = Appointment.objects.filter(patient=patient, status='Scheduled', appointment_date__gte=timezone.now().date()).count()
        prescriptions_count = Prescription.objects.filter(patient=patient).count()
        lab_reports_count = LabResult.objects.filter(request__patient=patient).count()

        context = {
            'patient': patient,
            'appointments': appointments,
            'payments': Payment.objects.filter(patient=patient),
            'upcoming_visits_count': upcoming_visits_count,
            'prescriptions_count': prescriptions_count,
            'lab_reports_count': lab_reports_count,
            'notifications': [], # Patient notifications disabled/removed
        }
        return render(request, 'patient_dashboard.html', context)
    except Patient.DoesNotExist:
        messages.error(request, "Patient profile not found")
        return redirect('login')

def patient_payments(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    try:
        patient = Patient.objects.get(user_id=user_id)
        
        payments = Payment.objects.filter(patient=patient).order_by('-payment_date', '-payment_id')
        
        # Calculate totals
        total_due = payments.filter(status='Pending').aggregate(Sum('amount'))['amount__sum'] or 0
        
        context = {
            'patient': patient,
            'payments': payments,
            'total_due': total_due
        }
        return render(request, 'patient_payments.html', context)
    except Patient.DoesNotExist:
        messages.error(request, "Patient profile not found")
        return redirect('login')

def download_invoice(request, payment_id):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    payment = get_object_or_404(Payment, payment_id=payment_id)
    
    # Security check: ensure user owns this payment
    # If user is admin/staff they might also view it, but for now restrict to owner
    if request.session.get('role') == 'Patient':
        if payment.patient.user_id != user_id:
            messages.error(request, "Unauthorized access to invoice.")
            return redirect('patient_dashboard')
            
    return render(request, 'invoice.html', {'payment': payment})

def patient_appointments(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    try:
        patient = Patient.objects.get(user_id=user_id)
        appointments = Appointment.objects.filter(patient=patient).select_related('doctor__department', 'department').order_by('-appointment_date')
        context = {
            'patient': patient,
            'appointments': appointments,
        }
        return render(request, 'patient_appointments.html', context)
    except Patient.DoesNotExist:
        messages.error(request, "Patient profile not found")
        return redirect('login')

def patient_medical_records(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    try:
        patient = Patient.objects.get(user_id=user_id)
        
        # Fetch records
        # "History" now drives off Completed Appointments to ensure all visits are listed
        history = Appointment.objects.filter(
            patient=patient, 
            status='Completed'
        ).select_related('doctor', 'department', 'doctor__department').prefetch_related('patienthistory_set').order_by('-appointment_date')

        prescriptions = Prescription.objects.filter(patient=patient).select_related('doctor').order_by('-created_at')
        lab_results = LabResult.objects.filter(request__patient=patient).select_related('request', 'lab_tech').order_by('-recorded_at')
        
        context = {
            'patient': patient,
            'history': history,
            'prescriptions': prescriptions,
            'lab_results': lab_results,
        }
        return render(request, 'patient_medical_records.html', context)
        
    except Patient.DoesNotExist:
        messages.error(request, "Patient profile not found")
        return redirect('login')

def reception_dashboard(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    # Dashboard Stats
    today = timezone.now().date()
    # today_appointments = Appointment.objects.filter(appointment_date=today).count() 
    # ^ Use this if we want strict equality, but sometimes time comparison can be tricky with naive dates. 
    # safer:
    today_appointments = Appointment.objects.filter(appointment_date=today).count()
    total_patients = Patient.objects.count()
    pending_appointments = Appointment.objects.filter(status='Scheduled', appointment_date__gte=today).count()
    available_doctors = Doctor.objects.count()

    # Recent Appointments
    recent_appointments = Appointment.objects.select_related('patient', 'doctor').order_by('-appointment_date', '-appointment_time')[:10]

    # Recent Messages
    recent_messages = ContactMessage.objects.all().order_by('-received_at')[:5]

    context = {
        'today_appointments_count': today_appointments,
        'total_patients_count': total_patients,
        'pending_appointments_count': pending_appointments,
        'available_doctors_count': available_doctors,
        'recent_appointments': recent_appointments,
        'recent_messages': recent_messages,
        'unread_messages_count': ContactMessage.objects.filter(is_read=False).count(),
    }
    return render(request, 'reception_dashboard.html', context)

def reception_appointments(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    appointments = Appointment.objects.select_related('patient', 'doctor', 'department').order_by('-appointment_date', '-appointment_time')
    return render(request, 'reception_appointments.html', {'appointments': appointments})

def reception_patients(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    patients = Patient.objects.all().order_by('-created_at')
    return render(request, 'reception_patients.html', {'patients': patients})

def reception_add_patient(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')

    if request.method == 'POST':
        # Simple manual form handling for now to create User + Patient
        email = request.POST.get('email')
        password = request.POST.get('password')
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        gender = request.POST.get('gender')
        age = request.POST.get('age')
        address = request.POST.get('address')
        
        # Check if email exists
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
        else:
            # Create User
            user = User(
                email=email,
                password=make_password(password),
                role_type='Patient',
                status='Active'
            )
            user.save()
            
            # Create Patient
            patient = Patient(
                user=user,
                full_name=full_name,
                phone=phone,
                gender=gender,
                age=age,
                address=address
            )
            patient.save()
            
            messages.success(request, 'Patient registered successfully.')
            return redirect('reception_patients')
            
    return render(request, 'reception_add_patient.html')

def reception_emergency(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    if request.method == 'POST':
        # Emergency Intake
        full_name = request.POST.get('full_name')
        gender = request.POST.get('gender')
        age = request.POST.get('age')
        reason = request.POST.get('reason')
        doctor_id = request.POST.get('doctor_id')
        
        # Auto-generate credentials for immediate access
        import uuid
        temp_id = str(uuid.uuid4())[:8]
        email = f"emergency.{temp_id}@hospital.local"
        password = make_password("emergency123")
        
        # Create User
        user = User.objects.create(
            role_type='Patient',
            email=email,
            password=password,
            status='Active'
        )
        
        # Create Patient
        patient = Patient.objects.create(
            user=user,
            full_name=full_name,
            gender=gender,
            age=age,
            is_emergency=True,
            address="Emergency Entry"
        )
        
        # Book Urgent Appointment
        doctor = None
        if doctor_id:
             doctor = Doctor.objects.get(doctor_id=doctor_id)
        
        appt = Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            appointment_date=timezone.now().date(),
            appointment_time=timezone.now().time(),
            reason=f"EMERGENCY: {reason}",
            priority='Urgent',
            status='Checked In'
        )
        
        # Vitals (if available from form)
        bp = request.POST.get('vitals_bp')
        hr = request.POST.get('vitals_hr')
        temp = request.POST.get('vitals_temp')
        spo2 = request.POST.get('vitals_spo2')

        # Create Emergency Case Record
        EmergencyCase.objects.create(
            patient=patient,
            doctor=doctor,
            appointment=appt,
            primary_concern=reason,
            age=age if age else None,
            gender=gender,
            triage_level='Red', # Defaulting to Red for quick intake, can be edited later
            status='Open',
            vitals_bp=bp,
            vitals_hr=hr,
            vitals_temp=temp,
            vitals_spo2=spo2
        )
        
        messages.success(request, f"Emergency patient {full_name} admitted.")
        return redirect('reception_emergency')

    # List active emergencies
    # Fetch from EmergencyCase table
    emergency_cases = EmergencyCase.objects.filter(
        status__in=['Open', 'Admitted']
    ).select_related('patient', 'doctor', 'doctor__department', 'appointment').order_by('-created_at')
    
    doctors = Doctor.objects.select_related('department').all()
    
    context = {
        'emergency_cases': emergency_cases,
        'available_doctors': doctors
    }
    return render(request, 'reception_emergency.html', context)

def delete_emergency_case(request, case_id):
    if not request.session.get('user_id'): return redirect('login')
    
    case = get_object_or_404(EmergencyCase, case_id=case_id)
    
    # 1. Delete Appointment (and thus Case via Cascade or direct)
    appt = case.appointment
    if appt:
        appt.delete() 
    else:
        case.delete()
        
    messages.success(request, "Emergency case and records removed.")
    return redirect('reception_emergency')

def lab_tech_dashboard(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    try:
        lab_tech = LabTechnician.objects.get(user_id=user_id)
        
        # Stats
        pending_count = LabRequest.objects.filter(status='Pending').count()
        completed_count = LabRequest.objects.filter(status='Completed').count()
        today_count = LabRequest.objects.filter(request_date__date=timezone.now().date()).count()
        
        # Requests
        pending_requests = LabRequest.objects.filter(status='Pending').select_related('patient', 'doctor').order_by('request_date')
        completed_requests = LabRequest.objects.filter(status='Completed').select_related('patient', 'doctor').order_by('-request_date')[:10]
        
        context = {
            'lab_tech': lab_tech,
            'pending_count': pending_count,
            'completed_count': completed_count,
            'today_count': today_count,
            'pending_requests': pending_requests,
            'completed_requests': completed_requests
        }
        return render(request, 'lab_tech_dashboard.html', context)
    except LabTechnician.DoesNotExist:
        messages.error(request, "Lab Technician profile not found.")
        return redirect('login')

def record_lab_result(request, request_id):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    lab_request = get_object_or_404(LabRequest, request_id=request_id)
    
    if request.method == 'POST':
        try:
            lab_tech = LabTechnician.objects.get(user_id=user_id)
            
            result_value = request.POST.get('result_value')
            remarks = request.POST.get('remarks')
            report_file = request.FILES.get('report_file')
            
            # Create Result
            LabResult.objects.create(
                request=lab_request,
                lab_tech=lab_tech,
                result_value=result_value,
                remarks=remarks,
                report_file=report_file,
                recorded_at=timezone.now()
            )
            
            # Update Request Status
            lab_request.status = 'Completed'
            lab_request.save()
            
            messages.success(request, 'Lab result recorded successfully.')
            return redirect('lab_tech_dashboard')
            
        except LabTechnician.DoesNotExist:
            return redirect('login')
            
    return render(request, 'record_lab_result.html', {'lab_request': lab_request})

from django.urls import reverse
import json

def lab_test_requests(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    # Get all pending requests, sorted by priority (Urgent first) and then date
    pending_requests_qs = LabRequest.objects.filter(status='Pending').select_related('patient', 'doctor').order_by(
        models.Case(models.When(priority='Urgent', then=0), default=1),
        'request_date'
    )
    
    # Serialize for Alpine.js
    requests_data = []
    for req in pending_requests_qs:
        requests_data.append({
            'request_id': req.request_id,
            'patient_name': req.patient.full_name if req.patient else "Unknown",
            'doctor_name': f"Dr. {req.doctor.full_name}" if req.doctor else "Unknown",
            'test_name': req.test_name,
            'priority': req.priority,
            'date': req.request_date.strftime('%b %d, %Y'),
            'timestamp': req.request_date.timestamp(),
            'status': req.status,
            'process_url': reverse('record_lab_result', args=[req.request_id])
        })
    
    requests_json = json.dumps(requests_data)
    
    return render(request, 'lab_test_requests.html', {
        'pending_requests': pending_requests_qs, 
        'requests_json': requests_json
    })

def lab_upload_results(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    # Same as pending for now, focused on upload action
    pending_requests = LabRequest.objects.filter(status='Pending').select_related('patient', 'doctor').order_by('-request_date')
    
    return render(request, 'lab_upload_results.html', {'pending_requests': pending_requests})

def lab_settings(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    try:
        user = User.objects.get(user_id=user_id)
        lab_tech = LabTechnician.objects.get(user=user)
        
        if request.method == 'POST':
            action = request.POST.get('action')
            
            if action == 'update_profile':
                full_name = request.POST.get('full_name')
                phone = request.POST.get('phone')
                email = request.POST.get('email')
                
                # Check email uniqueness if changed
                if email != user.email:
                    if User.objects.exclude(user_id=user.user_id).filter(email=email).exists():
                         messages.error(request, 'Email already in use.')
                         return redirect('lab_settings')
                    user.email = email
                    user.save()

                if full_name:
                    lab_tech.full_name = full_name
                if phone:
                    lab_tech.phone = phone
                lab_tech.save()
                
                messages.success(request, 'Profile updated successfully.')
                return redirect('lab_settings')
                
            elif action == 'change_password':
                current_password = request.POST.get('current_password')
                new_password = request.POST.get('new_password')
                confirm_password = request.POST.get('confirm_password')
                
                if not check_password(current_password, user.password):
                     messages.error(request, 'Incorrect current password.')
                elif new_password != confirm_password:
                    messages.error(request, 'New passwords do not match.')
                else:
                    user.password = make_password(new_password)
                    user.save()
                    messages.success(request, 'Password changed successfully.')
                    
                return redirect('lab_settings')
                
        return render(request, 'lab_settings.html', {'lab_tech': lab_tech, 'user': user})
    except (User.DoesNotExist, LabTechnician.DoesNotExist):
        return redirect('login')

# --- Admin Features ---

def admin_users(request):
    if not request.session.get('user_id'): return redirect('login')
    
    # Group users by role for organized display
    doctors = Doctor.objects.select_related('user', 'department').all().order_by('full_name')
    patients = Patient.objects.select_related('user').all().order_by('full_name')
    lab_techs = LabTechnician.objects.select_related('user').all().order_by('full_name')
    # Staff/Receptionists - Assuming Staff model exists for them
    staff_list = Staff.objects.select_related('user').all().order_by('full_name')
    
    context = {
        'doctors': doctors,
        'patients': patients,
        'lab_techs': lab_techs,
        'staff_list': staff_list,
        # 'users': ... kept if needed for generic list, but we are moving to categorization
    }
    return render(request, 'admin_users.html', context)



def delete_user(request, user_id):
    if not request.session.get('user_id'): return redirect('login')
    
    user = get_object_or_404(User, user_id=user_id)
    current_user_id = request.session.get('user_id')
    
    # Prevent deleting self
    if user.user_id == current_user_id:
        messages.error(request, 'You cannot delete your own account.')
    elif user.role_type == 'Admin':
         messages.error(request, 'Cannot delete other Administrators.')
    else:
        # Deleting the user will cascade delete the profile (Doctor, Patient, etc.) due to ForeignKey logic usually
        # But safest is to delete User object
        user.delete()
        messages.success(request, 'User account and associated profile deleted successfully.')
        
    return redirect('admin_users')

def admin_appointments(request):
    if not request.session.get('user_id'): return redirect('login')
    appointments = Appointment.objects.select_related('patient', 'doctor__department', 'department').all().order_by('-appointment_date')
    return render(request, 'admin_appointments.html', {'appointments': appointments})

def delete_appointment(request, appointment_id):
    if not request.session.get('user_id'): return redirect('login')
    
    appointment = get_object_or_404(Appointment, appointment_id=appointment_id)
    appointment.delete()
    
    messages.success(request, 'Appointment deleted successfully.')
    return redirect('admin_appointments')

def add_doctor(request):
    if not request.session.get('user_id'): return redirect('login')
    if request.method == 'POST':
        user_form = UserForm(request.POST)
        doctor_form = DoctorForm(request.POST)
        
        if user_form.is_valid() and doctor_form.is_valid():
            user = user_form.save(commit=False)
            user.role_type = 'Doctor'
            user.password = make_password(user.password) # Hash password
            user.save()
            
            doctor = doctor_form.save(commit=False)
            doctor.user = user
            doctor.save()
            
            messages.success(request, 'Doctor added successfully.')
            return redirect('admin_dashboard')
    else:
        user_form = UserForm()
        doctor_form = DoctorForm()
    
    return render(request, 'add_doctor.html', {'user_form': user_form, 'doctor_form': doctor_form})

def edit_doctor(request, doctor_id):
    if not request.session.get('user_id'): return redirect('login')
    doctor = get_object_or_404(Doctor, doctor_id=doctor_id)
    user = doctor.user
    
    if request.method == 'POST':
        doctor_form = DoctorForm(request.POST, instance=doctor)
        user_form = UserForm(request.POST, instance=user)
        
        # We might want to make email read-only or handle it carefully, but UserForm allows editing it.
        # However, for password, we shouldn't overwrite it with empty string if not changed. 
        # The UserForm usually expects password. Let's customize or just handle status manually if UserForm is too strict.
        
        # Simpler approach: Handle status manually as before, maintain DoctorForm, 
        # but also allow email update if needed.
        
        if doctor_form.is_valid():
            doctor_form.save()
            
            # Manual User updates
            new_status = request.POST.get('status')
            if new_status:
                user.status = new_status
                
            # If we want to allow email update (be careful with unique constraint):
            # new_email = request.POST.get('email')
            # if new_email and new_email != user.email: ...
            
            user.save()

            messages.success(request, 'Doctor updated successfully.')
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        doctor_form = DoctorForm(instance=doctor)
        user_form = UserForm(instance=user)
        
    # Get active notifications for the header
    notifications = EmergencyCase.objects.filter(
        status='Open', 
        created_at__gte=timezone.now() - timedelta(hours=1)
    ).order_by('-created_at')

    return render(request, 'edit_doctor.html', {
        'doctor_form': doctor_form, 
        'user_form': user_form, # Passed even if we only use it for initial data display in some fields if we change logic
        'doctor': doctor, 
        'current_status': user.status,
        'notifications': notifications
    })

def edit_patient(request, patient_id):
    if not request.session.get('user_id'): return redirect('login')
    patient = get_object_or_404(Patient, patient_id=patient_id)
    user = patient.user
    
    if request.method == 'POST':
        patient_form = PatientForm(request.POST, instance=patient)
        user_form = UserForm(request.POST, instance=user)
        
        if patient_form.is_valid():
            patient_form.save()
            
            # Manual User updates
            new_status = request.POST.get('status')
            if new_status:
                user.status = new_status
            user.save()

            messages.success(request, 'Patient updated successfully.')
            return redirect('admin_users')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        patient_form = PatientForm(instance=patient)
        user_form = UserForm(instance=user)
        
    # Get active notifications for the header
    notifications = EmergencyCase.objects.filter(
        status='Open', 
        created_at__gte=timezone.now() - timedelta(hours=1)
    ).order_by('-created_at')


    return render(request, 'edit_patient.html', {
        'patient_form': patient_form, 
        'user_form': user_form,
        'patient': patient, 
        'current_status': user.status,
        'notifications': notifications
    })

def edit_lab_tech(request, tech_id):
    if not request.session.get('user_id'): return redirect('login')
    tech = get_object_or_404(LabTechnician, lab_tech_id=tech_id)
    user = tech.user
    
    if request.method == 'POST':
        lab_tech_form = LabTechnicianForm(request.POST, instance=tech)
        user_form = UserForm(request.POST, instance=user)
        
        if lab_tech_form.is_valid():
            lab_tech_form.save()
            
            # Manual User updates
            new_status = request.POST.get('status')
            if new_status:
                user.status = new_status
            user.save()

            messages.success(request, 'Lab Technician updated successfully.')
            return redirect('admin_users')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        lab_tech_form = LabTechnicianForm(instance=tech)
        user_form = UserForm(instance=user)
        
    notifications = EmergencyCase.objects.filter(
        status='Open', 
        created_at__gte=timezone.now() - timedelta(hours=1)
    ).order_by('-created_at')

    return render(request, 'edit_lab_tech.html', {
        'lab_tech_form': lab_tech_form, 
        'user_form': user_form,
        'tech': tech, 
        'current_status': user.status,
        'notifications': notifications,
        'is_active': user.status == 'Active'
    })

def edit_staff(request, staff_id):
    if not request.session.get('user_id'): return redirect('login')
    staff = get_object_or_404(Staff, staff_id=staff_id)
    user = staff.user
    
    if request.method == 'POST':
        staff_form = StaffForm(request.POST, instance=staff)
        
        if staff_form.is_valid():
            staff = staff_form.save(commit=False)
            
            # Sync status
            new_status = request.POST.get('status')
            if new_status:
                staff.status = new_status
                user.status = new_status
                
            staff.save()
            user.save()

            messages.success(request, 'Staff member updated successfully.')
            return redirect('admin_users')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        staff_form = StaffForm(instance=staff)
        
    notifications = EmergencyCase.objects.filter(
        status='Open',
        created_at__gte=timezone.now() - timedelta(hours=1)
    ).order_by('-created_at')

    return render(request, 'edit_staff.html', {
        'staff_form': staff_form, 
        'staff': staff, 
        'current_status': user.status,
        'notifications': notifications,
        'is_active': user.status == 'Active'
    })

from django.http import HttpResponse

def admin_reports(request):
    if not request.session.get('user_id'): return redirect('login')
    
    # Financial Summary
    total_revenue = Payment.objects.aggregate(Sum('amount'))['amount__sum'] or 0
    pending_payments_count = Payment.objects.filter(status='Pending').count()
    
    # User Summary
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    
    context = {
        'total_revenue': total_revenue,
        'pending_payments_count': pending_payments_count,
        'total_patients': total_patients,
        'total_doctors': total_doctors,
    }
    return render(request, 'admin_reports.html', context)

def export_users_csv(request):
    if not request.session.get('user_id'): return redirect('login')
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="users_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['User ID', 'Email', 'Role', 'Status', 'Date Joined'])
    
    role_filter = request.GET.get('role')
    users = User.objects.all()
    if role_filter:
        users = users.filter(role_type=role_filter)
        
    for user in users:
        writer.writerow([user.user_id, user.email, user.role_type, user.status, user.created_at])
        
    return response

def export_finance_csv(request):
    if not request.session.get('user_id'): return redirect('login')
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="finance_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Payment ID', 'Patient Name', 'Amount', 'Status', 'Date'])
    
    payments = Payment.objects.select_related('patient').all()
    
    for pay in payments:
        writer.writerow([pay.payment_id, pay.patient.full_name, pay.amount, pay.status, pay.payment_date])
        
    return response

def admin_settings(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    user = User.objects.get(user_id=user_id)
    
    # Get or Create System Settings (Singleton)
    settings = SystemSettings.objects.first()
    if not settings:
        settings = SystemSettings.objects.create()
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'update_info':
            new_email = request.POST.get('email')
            # Check unique email if changed
            if new_email != user.email:
                if User.objects.filter(email=new_email).exists():
                    messages.error(request, 'Email already in use.')
                else:
                    user.email = new_email
                    user.save()
                    messages.success(request, 'Profile updated successfully.')
            
            # Update System Settings (Info)
            settings.hospital_name = request.POST.get('hospital_name', 'BetaCMS Hospital')
            settings.contact_email = request.POST.get('contact_email', 'admin@betacms.com')
            settings.save()
            messages.success(request, 'General details saved.')

        elif action == 'update_system':
            # Checkboxes: if present in POST, it's ON. If missing, it's OFF.
            m_mode = request.POST.get('maintenance_mode')
            print(f"DEBUG SAVE: Form maintenance_mode Value: {m_mode}")
            
            settings.maintenance_mode = m_mode == 'on'
            settings.allow_registration = request.POST.get('allow_registration') == 'on'
            settings.save()
            print(f"DEBUG SAVE: Saved DB Mode: {settings.maintenance_mode}")
            
            messages.success(request, 'System configuration updated.')
            
        elif action == 'change_password':
            current_password = request.POST.get('current_password')
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')
            
            if not check_password(current_password, user.password):
                 messages.error(request, 'Incorrect current password.')
            elif new_password != confirm_password:
                messages.error(request, 'New passwords do not match.')
            else:
                user.password = make_password(new_password)
                user.save()
                messages.success(request, 'Password changed successfully.')
                
        return redirect('admin_settings')

    context = {
        'user': user,
        'hospital_name': settings.hospital_name,
        'contact_email': settings.contact_email,
        'maintenance_mode': settings.maintenance_mode,
        'allow_registration': settings.allow_registration,
    }

    return render(request, 'admin_settings.html', context)

from django.core.management import call_command

def admin_download_backup(request):
    if not request.session.get('user_id'): return redirect('login')
    
    # Verify Admin
    user = User.objects.get(user_id=request.session['user_id'])
    if user.role_type != 'Admin':
        messages.error(request, "Unauthorized access.")
        return redirect('admin_dashboard')

    timestamp = timezone.now().strftime('%Y-%m-%d_%H-%M')
    filename = f"hms_backup_{timestamp}.json"
    
    response = HttpResponse(content_type='application/json')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    # Exclude sessions and contenttypes to keep it clean and focused on app data
    call_command('dumpdata', 'hospital', indent=2, stdout=response)
    
    return response

def toggle_user_status(request, user_id):
    if not request.session.get('user_id'): return redirect('login')
    user = get_object_or_404(User, user_id=user_id)
    if user.status == 'Active':
        user.status = 'Inactive'
    else:
        user.status = 'Active'
    user.save()

    # Sync with Staff profile if exists
    if hasattr(user, 'staff'):
        user.staff.status = user.status
        user.staff.save()

    messages.success(request, f'User status changed to {user.status}')
    return redirect(request.META.get('HTTP_REFERER', 'admin_dashboard'))


# --- Doctor Features ---

def doctor_appointments(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login') 
    
    try:
        doctor = Doctor.objects.get(user_id=user_id)
        # Fetch all appointments, ordered by date and time (newest first)
        appointments = Appointment.objects.filter(doctor=doctor).select_related('patient').order_by('-appointment_date', '-appointment_time')
        
        context = {
            'doctor': doctor,
            'appointments': appointments,
            'status_choices': Appointment.STATUS_CHOICES,
        }
        return render(request, 'doctor_appointments.html', context)
    except Doctor.DoesNotExist:
        messages.error(request, "Doctor profile not found")
        return redirect('login')

def update_appointment_status(request, appointment_id):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        if not user_id: return JsonResponse({'status': 'error', 'message': 'Unauthorized'}, status=401)
        
        try:
            # Verify the doctor owns this appointment
            doctor = Doctor.objects.get(user_id=user_id)
            appointment = Appointment.objects.get(appointment_id=appointment_id, doctor=doctor)
            
            # Parse JSON data if the request body is JSON
            import json
            try:
                data = json.loads(request.body)
                new_status = data.get('status')
            except json.JSONDecodeError:
                new_status = request.POST.get('status')

            if new_status in dict(Appointment.STATUS_CHOICES):
                appointment.status = new_status
                appointment.save()
                return JsonResponse({'status': 'success', 'message': f'Status updated to {new_status}'})
            else:
                return JsonResponse({'status': 'error', 'message': 'Invalid status'}, status=400)
                
        except (Doctor.DoesNotExist, Appointment.DoesNotExist):
            return JsonResponse({'status': 'error', 'message': 'Appointment not found or permission denied'}, status=404)
    
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)

def doctor_patients(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login') 
    
    try:
        doctor = Doctor.objects.get(user_id=user_id)
        # Get patients who have had appointments with this doctor
        # We use distinct() to avoid duplicates if a patient visited multiple times
        patients = Patient.objects.filter(appointment__doctor=doctor).distinct()
        
        context = {
            'doctor': doctor,
            'patients': patients,
        }
        return render(request, 'doctor_patients.html', context)
    except Doctor.DoesNotExist:
        messages.error(request, "Doctor profile not found")
        return redirect('login')

def doctor_patient_details(request, patient_id):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    try:
        doctor = Doctor.objects.get(user_id=user_id)
        patient = get_object_or_404(Patient, patient_id=patient_id)
        
        # Get history of visits
        history = PatientHistory.objects.filter(patient=patient).order_by('-visit_date')
        appointments = Appointment.objects.filter(patient=patient, doctor=doctor).order_by('-appointment_date')
        prescriptions = Prescription.objects.filter(patient=patient).order_by('-created_at')
        lab_results = LabResult.objects.filter(request__patient=patient).order_by('-recorded_at')

        context = {
            'doctor': doctor,
            'patient': patient,
            'history': history,
            'appointments': appointments,
            'prescriptions': prescriptions,
            'lab_results': lab_results
        }
        return render(request, 'doctor_patient_details.html', context)

    except Doctor.DoesNotExist:
        return redirect('login')

def doctor_prescriptions(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login') 
    
    try:
        doctor = Doctor.objects.get(user_id=user_id)
        prescriptions = Prescription.objects.filter(doctor=doctor).select_related('patient').order_by('-created_at')
        
        context = {
            'doctor': doctor,
            'prescriptions': prescriptions,
        }
        return render(request, 'doctor_prescriptions.html', context)
    except Doctor.DoesNotExist:
        messages.error(request, "Doctor profile not found")
        return redirect('login')

def add_prescription(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    try:
        doctor = Doctor.objects.get(user_id=user_id)
        
        if request.method == 'POST':
            form = PrescriptionForm(request.POST)
            if form.is_valid():
                prescription = form.save(commit=False)
                prescription.doctor = doctor
                prescription.save()
                messages.success(request, 'Prescription added successfully')
                return redirect('doctor_prescriptions')
        else:
            form = PrescriptionForm()
            # Filter patients to only those seen by this doctor (Appointments OR Emergency)
            appointment_patients = Patient.objects.filter(appointment__doctor=doctor)
            emergency_patients = Patient.objects.filter(emergencycase__doctor=doctor)
            patients = (appointment_patients | emergency_patients).distinct()
            form.fields['patient'].queryset = patients
            
            # Pre-select patient if provided in query param
            patient_id = request.GET.get('patient_id')
            if patient_id:
                form.fields['patient'].initial = patient_id

        context = {
            'doctor': doctor,
            'form': form,
            'is_edit': False
        }
        return render(request, 'add_prescription.html', context)
        
    except Doctor.DoesNotExist:
        return redirect('login')

def doctor_lab_reports(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    try:
        doctor = Doctor.objects.get(user_id=user_id)
        # Fetch lab requests made by this doctor
        lab_requests = LabRequest.objects.filter(doctor=doctor).select_related('patient').order_by('-request_date')
        
        context = {
            'doctor': doctor,
            'lab_requests': lab_requests,
        }
        return render(request, 'doctor_lab_reports.html', context)
    except Doctor.DoesNotExist:
        messages.error(request, "Doctor profile not found")
        return redirect('login')

def add_lab_request(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    try:
        doctor = Doctor.objects.get(user_id=user_id)
        
        if request.method == 'POST':
            form = LabRequestForm(request.POST)
            if form.is_valid():
                lab_req = form.save(commit=False)
                lab_req.doctor = doctor
                lab_req.save()
                messages.success(request, 'Lab request added successfully')
                return redirect('doctor_lab_reports')
        else:
            form = LabRequestForm()
            # Filter patients to only those seen by this doctor
            patients = Patient.objects.filter(appointment__doctor=doctor).distinct()
            form.fields['patient'].queryset = patients
            
            # Pre-select patient if provided in query param
            patient_id = request.GET.get('patient_id')
            if patient_id:
                form.fields['patient'].initial = patient_id

        context = {
            'doctor': doctor,
            'form': form,
        }
        return render(request, 'add_lab_request.html', context)
        
    except Doctor.DoesNotExist:
        return redirect('login')

def get_doctors_by_department(request):
    department_id = request.GET.get('department_id')
    if not department_id:
        return JsonResponse({'doctors': []})
    
    doctors = Doctor.objects.filter(department_id=department_id, user__status='Active').values('doctor_id', 'full_name')
    return JsonResponse({'doctors': list(doctors)})


def get_doctor_slots(request):
    doctor_id = request.GET.get('doctor_id')
    date_str = request.GET.get('date')
    
    if not doctor_id or not date_str:
        return JsonResponse({'slots': []})
    
    try:
        query_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        today = timezone.now().date()
        
        # Validate Range (3 Days into future + Today)
        if not (today <= query_date <= today + timedelta(days=3)):
             return JsonResponse({'error': 'Booking only allowed for next 3 days', 'slots': []})
            
        doctor = Doctor.objects.get(doctor_id=doctor_id)
        
        # Check Leave
        if DoctorLeave.objects.filter(doctor=doctor, leave_date=query_date, status='Approved').exists():
            return JsonResponse({'error': 'Doctor is on leave', 'slots': []})
            
        # Check Schedule
        day_of_week = query_date.weekday() # 0=Mon, 6=Sun
        
        # Sunday Check
        if day_of_week == 6 and not doctor.is_emergency_doctor:
             return JsonResponse({'error': 'Doctor not available on Sundays', 'slots': []})

        try:
            schedule = DoctorSchedule.objects.get(doctor=doctor, day_of_week=day_of_week, is_active=True)
        except DoctorSchedule.DoesNotExist:
             return JsonResponse({'error': 'Doctor has no schedule for this day', 'slots': []})
             
        # Generate Slots
        slots = []
        # Convert times to full datetime for easier math
        start_dt = datetime.combine(query_date, schedule.start_time)
        end_dt = datetime.combine(query_date, schedule.end_time)
        
        duration = doctor.slot_duration # minutes
        
        # Fetch booked slots
        booked_times = Appointment.objects.filter(
            doctor=doctor, 
            appointment_date=query_date
        ).exclude(status='Cancelled').values_list('appointment_time', flat=True)
        
        current_dt = start_dt
        while current_dt + timedelta(minutes=duration) <= end_dt:
            time_val = current_dt.time()
            # formatting
            time_str = time_val.strftime('%H:%M')
            
            # Simple check: exact match
            # In a real app, we might check overlaps, but with fixed slots, equality is safe
            if time_val not in booked_times:
                slots.append(time_str)
            
            current_dt += timedelta(minutes=duration)
            
        return JsonResponse({'slots': slots})
        
    except Exception as e:
        return JsonResponse({'error': str(e), 'slots': []})

def book_appointment(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    try:
        patient = Patient.objects.get(user_id=user_id)
        
        if request.method == 'POST':
            form = AppointmentForm(request.POST)
            # The form cleaning might fail if time is not in standard format or customized?
            # Standard AppointmentForm uses TimeInput which accepts HH:MM.
            
            if form.is_valid():
                appointment = form.save(commit=False)
                
                # --- Server Side Strict Validation ---
                doctor = appointment.doctor
                date = appointment.appointment_date
                time_val = appointment.appointment_time
                
                # 1. Check Date Range
                today = timezone.now().date()
                if not (today <= date <= today + timedelta(days=3)):
                    messages.error(request, "Appointments can only be booked for the next 3 days.")
                    return redirect('book_appointment')

                # 2. Check Availability (Re-run logic essentially)
                if DoctorLeave.objects.filter(doctor=doctor, leave_date=date, status='Approved').exists():
                    messages.error(request, "Doctor is on leave.")
                    return redirect('book_appointment')
                
                # 3. Check Duplicate
                if Appointment.objects.filter(doctor=doctor, appointment_date=date, appointment_time=time_val).exclude(status='Cancelled').exists():
                    messages.error(request, "This slot was just booked by someone else.")
                    return redirect('book_appointment')
                
                # 4. Check Weekday
                if date.weekday() == 6 and not doctor.is_emergency_doctor:
                    messages.error(request, "Doctor not available appointments on Sundays.")
                    return redirect('book_appointment')
                
                appointment.patient = patient
                appointment.status = 'Scheduled'
                appointment.save()
                
                # Create Pending Payment
                payment = Payment.objects.create(
                    patient=patient,
                    appointment=appointment,
                    service_name='Doctor Consultation',
                    amount=500.00,
                    status='Pending'
                )
                
                messages.success(request, 'Appointment booked. Proceed to payment.')
                return redirect('checkout_payment', payment_id=payment.payment_id)
            else:
                 messages.error(request, "Invalid form data.")
        else:
            form = AppointmentForm()
            
        return render(request, 'book_appointment.html', {'form': form, 'patient': patient})
        
    except Patient.DoesNotExist:
        messages.error(request, "Patient profile not found")
        return redirect('login')

def checkout_payment(request, payment_id):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    payment = get_object_or_404(Payment, payment_id=payment_id)
    
    if request.method == 'POST':
        # Simulate Payment Processing
        payment.status = 'Paid'
        payment.payment_method = request.POST.get('payment_method', 'Credit Card')
        payment.payment_date = timezone.now()
        payment.save()
        
        # Send Email (simulated)
        messages.success(request, f"Payment of ₹{payment.amount} successful! Transaction ID: TXN{payment.payment_id}8829")
        return redirect('patient_payments')
        
    return render(request, 'checkout.html', {'payment': payment})

def patient_settings(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    try:
        # 1. Fetch User first to ensure validity
        user = User.objects.get(user_id=user_id)
        
        # 2. Fetch Patient linked to this User
        patient = Patient.objects.get(user=user)
        
        if request.method == 'POST':
            action = request.POST.get('action')
            
            if action == 'update_profile':
                new_email = request.POST.get('email')
                new_name = request.POST.get('name')
                new_phone = request.POST.get('phone')
                new_address = request.POST.get('address')
                
                # Validation: Check email uniqueness ONLY if it's different from current
                if new_email != user.email and User.objects.exclude(user_id=user.user_id).filter(email=new_email).exists():
                    messages.error(request, "Email already in use.")
                else:
                    # Update User
                    user.email = new_email
                    user.save()
                    
                    # Update Patient
                    patient.full_name = new_name
                    patient.phone = new_phone
                    patient.address = new_address
                    patient.save()
                    
                    messages.success(request, "Profile updated successfully.")
                    return redirect('patient_settings') # Redirect to force fresh GET
            
            elif action == 'change_password':
                current_password = request.POST.get('current_password')
                new_password = request.POST.get('new_password')
                confirm_password = request.POST.get('confirm_password')
                
                if not check_password(current_password, user.password):
                    messages.error(request, "Incorrect current password.")
                elif new_password != confirm_password:
                    messages.error(request, "New passwords do not match.")
                else:
                    user.password = make_password(new_password)
                    user.save()
                    messages.success(request, "Password changed successfully.")
                    return redirect('patient_settings')

        return render(request, 'patient_settings.html', {'patient': patient, 'user': user})
        
    except (User.DoesNotExist, Patient.DoesNotExist):
        messages.error(request, "Profile not found.")
        return redirect('login')

# --- Contact Us ---
from django.views.decorators.csrf import csrf_exempt

def contact_us(request):
    if request.method == 'POST':
        try:
            # Parse JSON if applicable for fetch requests
            import json
            if request.content_type == 'application/json':
                data = json.loads(request.body)
                name = data.get('name')
                email = data.get('email')
                phone = data.get('phone')
                subject = data.get('subject')
                message = data.get('message')
            else:
                name = request.POST.get('name')
                email = request.POST.get('email')
                phone = request.POST.get('phone')
                subject = request.POST.get('subject')
                message = request.POST.get('message')

            ContactMessage.objects.create(
                name=name,
                email=email,
                phone=phone,
                subject=subject,
                message=message
            )
            return JsonResponse({'status': 'success', 'message': 'Message sent successfully!'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)

def reception_messages(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    # Optional: Check if user is receptionist
    user = User.objects.get(user_id=user_id)
    if user.role_type not in ['Receptionist', 'Staff', 'Admin']:
         messages.error(request, 'Unauthorized')
         return redirect('home')

    contact_messages = ContactMessage.objects.all().order_by('-received_at')
    unread_messages_count = ContactMessage.objects.filter(is_read=False).count()
    
    return render(request, 'reception_messages.html', {
        'contact_messages': contact_messages,
        'unread_messages_count': unread_messages_count
    })

# --- Emergency Dashboards & Analysis ---

def doctor_emergency(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    # Verify Doctor
    try:
        doctor = Doctor.objects.get(user_id=user_id)
    except Doctor.DoesNotExist:
         messages.error(request, 'Access Denied')
         return redirect('home')

    # Fetch active cases
    emergency_cases = EmergencyCase.objects.filter(status__in=['Open', 'Admitted']).select_related('patient', 'doctor').order_by(
        models.Case(models.When(triage_level='Red', then=0), models.When(triage_level='Orange', then=1), default=2),
        '-created_at'
    )
    
    return render(request, 'doctor_emergency.html', {'emergency_cases': emergency_cases})

def admin_emergency(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    # Verify Admin (Strict check recommended)
    # if request.session.get('role') != 'Admin': ...

    # Stats
    total_cases = EmergencyCase.objects.count()
    open_cases = EmergencyCase.objects.filter(status='Open').count()
    admitted_cases = EmergencyCase.objects.filter(status='Admitted').count()
    discharged_cases = EmergencyCase.objects.filter(status='Discharged').count()
    
    # High Priority Table
    high_priority_cases = EmergencyCase.objects.filter(
        status__in=['Open', 'Admitted'],
        triage_level__in=['Red', 'Orange']
    ).select_related('patient', 'doctor').order_by('triage_level', '-created_at')

    context = {
        'total_cases': total_cases,
        'open_cases': open_cases,
        'admitted_cases': admitted_cases,
        'discharged_cases': discharged_cases,
        'high_priority_cases': high_priority_cases
    }
    return render(request, 'admin_emergency.html', context)

def admin_emergency_analysis_pdf(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    # Data gathering (same as admin dashboard + more active list)
    total_cases = EmergencyCase.objects.count()
    open_cases = EmergencyCase.objects.filter(status='Open').count()
    admitted_cases = EmergencyCase.objects.filter(status='Admitted').count()
    discharged_cases = EmergencyCase.objects.filter(status='Discharged').count()
    
    high_priority_cases = EmergencyCase.objects.filter(
        status__in=['Open', 'Admitted'],
        triage_level__in=['Red', 'Orange']
    ).select_related('patient').order_by('triage_level', '-created_at')

    context = {
        'total_cases': total_cases,
        'open_cases': open_cases,
        'admitted_cases': admitted_cases,
        'discharged_cases': discharged_cases,
        'high_priority_cases': high_priority_cases,
        'generated_at': timezone.now()
    }
    
    template_path = 'admin_emergency_pdf.html'
    template = get_template(template_path)
    html = template.render(context)
    
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
    
    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="emergency_analysis_report.pdf"'
        return response
    
    return HttpResponse("Error generating PDF", status=500)

def admin_backup(request):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    # Imports needed locally
    import os
    from django.conf import settings
    from django.template.loader import render_to_string
    from xhtml2pdf import pisa
    from datetime import datetime
    import csv
    from .models import Department, Admin, LoginHistory, SystemSettings
    
    # 1. Handle Backup Creation
    if request.method == 'POST' and 'create_backup' in request.POST:
        
        # Create 'backup' directory if not exists
        backup_root = os.path.join(settings.BASE_DIR, 'backup')
        if not os.path.exists(backup_root):
             os.makedirs(backup_root)
             
        # Create Timestamped Folder
        timestamp = timezone.now().strftime('%Y-%m-%d_%H-%M-%S')
        current_backup_dir = os.path.join(backup_root, timestamp)
        os.makedirs(current_backup_dir)
        
        # Create subdirectories for PDF and CSV
        pdf_dir = os.path.join(current_backup_dir, 'pdf')
        csv_dir = os.path.join(current_backup_dir, 'csv')
        os.makedirs(pdf_dir)
        os.makedirs(csv_dir)
        
        # List of Models to Backup
        models_to_backup = [
            (User, 'Users'),
            (Doctor, 'Doctors'),
            (Patient, 'Patients'),
            (Staff, 'Staff'),
            (LabTechnician, 'LabTechnicians'),
            (Appointment, 'Appointments'),
            (Prescription, 'Prescriptions'),
            (LabRequest, 'LabRequests'),
            (EmergencyCase, 'EmergencyCases'),
            (Payment, 'Payments'),
        ]
        
        failed_models = []
        
        for model_class, name in models_to_backup:
            try:
                objects = model_class.objects.all()
                
                # Prepare data rows
                fields = model_class._meta.fields
                # Generate CSV first (Data Safety)
                csv_path = os.path.join(csv_dir, f'{name}.csv')
                with open(csv_path, 'w', newline='', encoding='utf-8') as csv_file:
                    writer = csv.writer(csv_file)
                    # Write Header
                    writer.writerow([str(f.verbose_name) for f in fields])
                    # Write Data
                    # Re-create full data rows for CSV (non-truncated)
                    full_rows = []
                    for obj in objects:
                         r = []
                         for field in fields:
                             val = getattr(obj, field.name)
                             r.append(str(val) if val is not None else '-')
                         full_rows.append(r)
                    writer.writerows(full_rows)

                # Prepare Data for PDF (Truncated)
                pdf_rows = []
                for row_data in full_rows:
                    pdf_row = []
                    for cell in row_data:
                        # Aggressively truncate for PDF stability
                        if len(cell) > 150:
                            pdf_row.append(cell[:150] + "...")
                        else:
                            pdf_row.append(cell)
                    pdf_rows.append(pdf_row)

                # Calculate Column Width
                num_cols = len(fields)
                col_width = f"{98/num_cols}%" if num_cols > 0 else "100%"

                # Render HTML for PDF
                html_context = {
                    'title': name, 
                    'fields': [str(f.verbose_name) for f in fields], 
                    'data_rows': pdf_rows,
                    'col_width': col_width
                }
                html_content = render_to_string('backup_pdf_template.html', html_context)
                
                # Generate PDF
                pdf_path = os.path.join(pdf_dir, f'{name}.pdf')
                with open(pdf_path, "wb") as pdf_file:
                    pisa_status = pisa.CreatePDF(html_content, dest=pdf_file)
                    if pisa_status.err:
                        failed_models.append(f"{name} (PDF Error)")
                        
            except Exception as e:
                import traceback
                error_trace = traceback.format_exc()
                # Split trace to keep it short for UI but informative
                short_trace = error_trace.split('\n')[-2] if len(error_trace.split('\n')) > 1 else str(e)
                failed_models.append(f"{name}: {str(e)} - {short_trace}")

        # ---------------------------
        # 3. Generate SQL Dump
        # ---------------------------
        try:
            sql_dir = os.path.join(current_backup_dir, 'sql')
            os.makedirs(sql_dir)
            sql_path = os.path.join(sql_dir, 'database_dump.sql')
            
            with open(sql_path, 'w', encoding='utf-8') as f:
                f.write(f"-- HMS Database Backup\n-- Generated: {timestamp}\n\n")
                
                for model_class, name in models_to_backup:
                    table_name = model_class._meta.db_table
                    f.write(f"-- Table: {name} ({table_name})\n")
                    f.write(f"----------------------------------------------------------\n")
                    
                    # 1. Schema (Simplified CREATE TABLE)
                    # Note: This is an approximation based on Django models standard SQL types
                    fields = model_class._meta.fields
                    create_stmt = f"CREATE TABLE IF NOT EXISTS {table_name} (\n"
                    col_defs = []
                    for field in fields:
                        col_type = "TEXT" # Default
                        if field.get_internal_type() == 'AutoField': col_type = "INTEGER PRIMARY KEY AUTOINCREMENT"
                        elif field.get_internal_type() in ['IntegerField', 'PositiveIntegerField']: col_type = "INTEGER"
                        elif field.get_internal_type() in ['FloatField', 'DecimalField']: col_type = "REAL"
                        elif field.get_internal_type() == 'BooleanField': col_type = "BOOLEAN"
                        elif field.get_internal_type() in ['DateTimeField', 'DateField']: col_type = "DATETIME"
                        
                        col_defs.append(f"    {field.column} {col_type}")
                    
                    create_stmt += ",\n".join(col_defs)
                    create_stmt += "\n);\n\n"
                    f.write(create_stmt)
                    
                    # 2. Data (INSERT statements)
                    objects = model_class.objects.all()
                    for obj in objects:
                        vals = []
                        for field in fields:
                            val = getattr(obj, field.name)
                            if val is None:
                                vals.append("NULL")
                            elif isinstance(val, (int, float)):
                                vals.append(str(val))
                            elif field.get_internal_type() == 'BooleanField':
                                vals.append('1' if val else '0')
                            else:
                                # Escape single quotes for SQL
                                safe_val = str(val).replace("'", "''")
                                vals.append(f"'{safe_val}'")
                                
                        cols = ", ".join([field.column for field in fields])
                        values = ", ".join(vals)
                        f.write(f"INSERT INTO {table_name} ({cols}) VALUES ({values});\n")
                    
                    f.write("\n\n")

            # 3.1 Generate Secondary SQL Dump (System & Logs)
            secondary_models = [
                (Department, 'Departments'),
                (Admin, 'Admins'),
                (LabResult, 'LabResults'),
                (PatientHistory, 'PatientHistory'),
                (LoginHistory, 'LoginHistory'),
                (ContactMessage, 'ContactMessages'),
                (DoctorSchedule, 'DoctorSchedules'),
                (DoctorLeave, 'DoctorLeaves'),
                (SystemSettings, 'SystemSettings'),
            ]
            
            sql_path_secondary = os.path.join(sql_dir, 'secondary_data.sql')
            with open(sql_path_secondary, 'w', encoding='utf-8') as f:
                f.write(f"-- HMS Secondary Data Backup\n-- Generated: {timestamp}\n\n")
                
                for model_class, name in secondary_models:
                    try:
                        table_name = model_class._meta.db_table
                        f.write(f"-- Table: {name} ({table_name})\n")
                        f.write(f"----------------------------------------------------------\n")
                        
                        # Schema
                        fields = model_class._meta.fields
                        create_stmt = f"CREATE TABLE IF NOT EXISTS {table_name} (\n"
                        col_defs = []
                        for field in fields:
                            col_type = "TEXT"
                            if field.get_internal_type() == 'AutoField': col_type = "INTEGER PRIMARY KEY AUTOINCREMENT"
                            elif field.get_internal_type() in ['IntegerField', 'PositiveIntegerField']: col_type = "INTEGER"
                            elif field.get_internal_type() in ['FloatField', 'DecimalField']: col_type = "REAL"
                            elif field.get_internal_type() == 'BooleanField': col_type = "BOOLEAN"
                            elif field.get_internal_type() in ['DateTimeField', 'DateField']: col_type = "DATETIME"
                            col_defs.append(f"    {field.column} {col_type}")
                        
                        create_stmt += ",\n".join(col_defs)
                        create_stmt += "\n);\n\n"
                        f.write(create_stmt)
                        
                        # Data
                        objects = model_class.objects.all()
                        for obj in objects:
                            vals = []
                            for field in fields:
                                val = getattr(obj, field.name)
                                if val is None:
                                    vals.append("NULL")
                                elif isinstance(val, (int, float)):
                                    vals.append(str(val))
                                elif field.get_internal_type() == 'BooleanField':
                                    vals.append('1' if val else '0')
                                else:
                                    safe_val = str(val).replace("'", "''")
                                    vals.append(f"'{safe_val}'")
                                    
                            cols = ", ".join([field.column for field in fields])
                            values = ", ".join(vals)
                            f.write(f"INSERT INTO {table_name} ({cols}) VALUES ({values});\n")
                        f.write("\n\n")
                    except Exception as e:
                         f.write(f"-- Error backing up {name}: {str(e)}\n\n")
                    
        except Exception as e:
            failed_models.append(f"SQL Generation: {str(e)}")

        if failed_models:
             messages.warning(request, f'Backup completed with errors in: {", ".join(failed_models)}')
        else:
             messages.success(request, f'Backup created successfully: {timestamp}')
            
        return redirect('admin_backup')

    # 2. List Existing Backups
    backup_root = os.path.join(settings.BASE_DIR, 'backup')
    backups = []
    
    if os.path.exists(backup_root):
        try:
            for entry in os.scandir(backup_root):
               if entry.is_dir():
                   # Get creation time
                   try:
                       created_time = datetime.fromtimestamp(entry.stat().st_ctime)
                   except:
                       created_time = timezone.now()
                   backups.append({'name': str(entry.name), 'created': created_time})
        except Exception:
            pass
               
    # Sort by Newest First
    try:
        backups.sort(key=lambda x: x['name'], reverse=True)
    except:
        pass
    
     # Get active notifications for the header (Standard for admin pages)
    notifications = EmergencyCase.objects.filter(
        status='Open', 
        created_at__gte=timezone.now() - timedelta(hours=1)
    ).order_by('-created_at')

    return render(request, 'admin_backup.html', {'backups': backups, 'notifications': notifications})

def delete_backup(request, backup_name):
    user_id = request.session.get('user_id')
    if not user_id: return redirect('login')
    
    import os
    import shutil
    from django.conf import settings
    
    backup_root = os.path.join(settings.BASE_DIR, 'backup')
    
    # Security Check: Prevent Directory Traversal
    # Ensure the backup_name contains only safe characters (alphanumeric, -, _)
    # and doesn't contain path separators
    if '..' in backup_name or '/' in backup_name or '\\' in backup_name:
         messages.error(request, 'Invalid backup name.')
         return redirect('admin_backup')
         
    target_dir = os.path.join(backup_root, backup_name)
    
    if os.path.exists(target_dir):
        try:
            shutil.rmtree(target_dir)
            messages.success(request, f'Backup deleted successfully: {backup_name}')
        except Exception as e:
            messages.error(request, f'Failed to delete backup: {str(e)}')
    else:
        messages.error(request, 'Backup not found.')
        
    return redirect('admin_backup')
