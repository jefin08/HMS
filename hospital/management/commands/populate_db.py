import random
from datetime import datetime, timedelta, date, time
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.hashers import make_password
from hospital.models import (
    User, Department, Doctor, Patient, Staff, LabTechnician, Admin,
    Appointment, Prescription, LabRequest, LabResult, Payment
)

class Command(BaseCommand):
    help = 'Populates the database with realistic sample data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Clearing existing data...')
        # Clear data in reverse order of dependencies
        Payment.objects.all().delete()
        LabResult.objects.all().delete()
        LabRequest.objects.all().delete()
        Prescription.objects.all().delete()
        Appointment.objects.all().delete()
        Admin.objects.all().delete()
        LabTechnician.objects.all().delete()
        Staff.objects.all().delete()
        Patient.objects.all().delete()
        Doctor.objects.all().delete()
        Department.objects.all().delete()
        User.objects.all().delete()

        self.stdout.write('Creating Departments...')
        depts = [
            ('Cardiology', 'Heart and cardiovascular system care'),
            ('Neurology', 'Nervous system disorders'),
            ('Pediatrics', 'Medical care for infants and children'),
            ('Orthopedics', 'Musculoskeletal system care'),
            ('Ophthalmology', 'Eye and vision care'),
            ('General Surgery', 'Surgical treatment for various conditions')
        ]
        dept_objs = []
        for name, desc in depts:
            d = Department.objects.create(name=name, description=desc)
            dept_objs.append(d)

        self.stdout.write('Creating Users & Profiles...')

        # 1. Admin
        admin_user = User.objects.create(
            role_type='Admin',
            email='admin@hms.com',
            password=make_password('admin123'),
            status='Active'
        )
        Admin.objects.create(user=admin_user, full_name='Super Administrator')

        # 2. Doctors (One for each department)
        doctors = []
        doc_names = ['Dr. Sarah Smith', 'Dr. James Wilson', 'Dr. Emily Chen', 'Dr. Michael Chang', 'Dr. Lisa Ray', 'Dr. Robert Ford']
        for i, dept in enumerate(dept_objs):
            u = User.objects.create(
                role_type='Doctor',
                email=f'doctor{i+1}@hms.com',
                password=make_password('doc123'),
                status='Active'
            )
            doc = Doctor.objects.create(
                user=u,
                department=dept,
                full_name=doc_names[i],
                specialization=dept.name,
                phone=f'555-010{i}',
                schedule_details={"mon": "09:00-17:00", "tue": "09:00-17:00", "wed": "09:00-17:00"}
            )
            doctors.append(doc)

        # 3. Lab Technician
        tech_user = User.objects.create(
            role_type='Lab Technician',
            email='lab@hms.com',
            password=make_password('lab123'),
            status='Active'
        )
        lab_tech = LabTechnician.objects.create(
            user=tech_user,
            full_name='Tech. David Miller',
            phone='555-0200'
        )

        # 4. Reception Staff
        staff_user = User.objects.create(
            role_type='Staff',
            email='reception@hms.com',
            password=make_password('staff123'),
            status='Active'
        )
        Staff.objects.create(
            user=staff_user,
            full_name='Jennifer Lopez',
            designation='Receptionist',
            phone='555-0300'
        )

        # 5. Patients
        patients = []
        patient_data = [
            ('John Doe', 'Male', 35, '1988-05-12'),
            ('Alice Cooper', 'Female', 29, '1994-08-23'),
            ('Bob Martin', 'Male', 50, '1973-11-05'),
            ('Clara Oswald', 'Female', 24, '1999-02-28'),
            ('Danny Pink', 'Male', 40, '1983-06-15')
        ]
        
        for i, (name, gender, age, dob_str) in enumerate(patient_data):
            u = User.objects.create(
                role_type='Patient',
                email=f'patient{i+1}@gmail.com',
                password=make_password('pat123'),
                status='Active'
            )
            pat = Patient.objects.create(
                user=u,
                full_name=name,
                gender=gender,
                age=age,
                dob=datetime.strptime(dob_str, '%Y-%m-%d').date(),
                phone=f'555-090{i}',
                address=f'{100+i} Main St, New York, NY'
            )
            patients.append(pat)

        self.stdout.write('Creating Appointments & Operations...')
        
        # Create some appointments
        # Past appointments
        for i in range(5):
            appt_date = date.today() - timedelta(days=random.randint(1, 10))
            doc = random.choice(doctors)
            pat = random.choice(patients)
            
            appt = Appointment.objects.create(
                patient=pat,
                doctor=doc,
                department=doc.department,
                appointment_date=appt_date,
                appointment_time=time(random.randint(9, 16), 0),
                reason='Regular Checkup',
                status='Completed'
            )
            
            # Prescription for past appointment
            Prescription.objects.create(
                appointment=appt,
                patient=pat,
                doctor=doc,
                medicine_name='Amoxicillin 500mg',
                dosage='1 tablet',
                frequency='3 times a day',
                duration='5 days',
                instructions='Take after food'
            )
            
            # Payment for past appointment
            Payment.objects.create(
                patient=pat,
                appointment=appt,
                service_name='Consultation Fee',
                amount=150.00,
                payment_method='Cash',
                status='Paid',
                payment_date=timezone.now() - timedelta(days=random.randint(1, 10))
            )

        # Future appointments
        for i in range(3):
            appt_date = date.today() + timedelta(days=random.randint(1, 7))
            doc = random.choice(doctors)
            pat = random.choice(patients)
            
            Appointment.objects.create(
                patient=pat,
                doctor=doc,
                department=doc.department,
                appointment_date=appt_date,
                appointment_time=time(random.randint(9, 16), 30),
                reason='Follow up',
                status='Scheduled'
            )

        # Lab Requests
        req = LabRequest.objects.create(
            patient=patients[0],
            doctor=doctors[0],
            test_name='Blood Count (CBC)',
            status='Completed'
        )
        LabResult.objects.create(
            request=req,
            lab_tech=lab_tech,
            result_value='Hemoglobin: 14.5 g/dL (Normal)',
            remarks='All parameters within normal range.'
        )
        
        LabRequest.objects.create(
            patient=patients[1],
            doctor=doctors[1],
            test_name='MRI Scan',
            status='Pending'
        )

        self.stdout.write(self.style.SUCCESS(f'Successfully populated database with:'))
        self.stdout.write(f'- {len(depts)} Departments')
        self.stdout.write(f'- {len(doctors)} Doctors')
        self.stdout.write(f'- {len(patients)} Patients')
        self.stdout.write(f'- Appointments, Prescriptions, Lab Results, and Payments.')
