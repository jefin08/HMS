
import os
import django
import sys

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hms_core.settings')
django.setup()

from hospital.models import User, Patient, Appointment, Payment, Doctor
from django.urls import reverse
from django.utils import timezone

def run_test():
    print("--- Starting Payment Flow Debug ---")
    
    # 1. Get/Create User and Patient
    try:
        user = User.objects.filter(role_type='Patient').first()
        if not user:
            print("No patient user found. Creating dummy.")
            user = User.objects.create(username='test_pat', role_type='Patient', user_id='P999')
        
        patient = Patient.objects.filter(user=user).first()
        if not patient:
            patient = Patient.objects.create(user=user, full_name="Test Patient", phone="123")
        
        print(f"Using Patient: {patient.full_name} (ID: {patient.patient_id})")
        
    except Exception as e:
        print(f"Error getting patient: {e}")
        return

    # 2. Simulate Booking (Creation of Payment)
    try:
        # Need a doctor
        doctor = Doctor.objects.first()
        if not doctor:
            doctor = Doctor.objects.create(full_name='Test Doc', params='Spec')
            
        print("Creating dummy appointment...")
        appt = Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            appointment_date=timezone.now(),
            appointment_time=timezone.now().time(),
            status='Scheduled'
        )
        
        print("Creating pending payment...")
        payment = Payment.objects.create(
            patient=patient,
            appointment=appt,
            service_name='Debug Consultation',
            amount=500.00,
            status='Pending'
        )
        print(f"Payment Created: ID {payment.payment_id}, Status: {payment.status}")
        
    except Exception as e:
        print(f"Error creating payment: {e}")
        return

    # 3. Simulate Checkout URL generation
    try:
        url = reverse('checkout_payment', args=[payment.payment_id])
        print(f"Generated Checkout URL: {url}")
    except Exception as e:
        print(f"Error generating URL: {e}")

    # 4. Simulate Payment Success Logic
    try:
        print("Simulating 'Pay' action...")
        payment.status = 'Paid'
        payment.payment_method = 'Debug Card'
        payment.payment_date = timezone.now()
        payment.save()
        
        # Verify
        p_refreshed = Payment.objects.get(payment_id=payment.payment_id)
        print(f"Payment Updated: ID {p_refreshed.payment_id}, Status: {p_refreshed.status}, Method: {p_refreshed.payment_method}")
        
        if p_refreshed.status == 'Paid':
            print("SUCCESS: Payment flow logic works on DB level.")
        else:
            print("FAILURE: Payment status not updated.")
            
    except Exception as e:
        print(f"Error updating payment: {e}")

if __name__ == '__main__':
    run_test()
