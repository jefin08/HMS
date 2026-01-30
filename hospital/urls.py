from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.home, name='home'),
    path('maintenance/', views.maintenance, name='maintenance'),

    path('index.html', views.home, name='home_html'),
    path('login.html', views.login_view, name='login'), 
    path('signup.html', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),    
    # Dashboards
    path('admin_dashboard.html', views.admin_dashboard, name='admin_dashboard'),
    path('doctor_dashboard.html', views.doctor_dashboard, name='doctor_dashboard'),
    path('patient_dashboard.html', views.patient_dashboard, name='patient_dashboard'),
    path('patient_appointments.html', views.patient_appointments, name='patient_appointments'),
    # path('patient_payments.html' ... ) was not explicitly in urls.py before? waiting to be added
    path('patient_payments.html', views.patient_payments, name='patient_payments'),
    path('download_invoice/<int:payment_id>/', views.download_invoice, name='download_invoice'),
    path('patient_medical_records.html', views.patient_medical_records, name='patient_medical_records'),
    path('patient_settings.html', views.patient_settings, name='patient_settings'),
    path('get_doctor_slots/', views.get_doctor_slots, name='get_doctor_slots'),
    path('get_doctors_by_department/', views.get_doctors_by_department, name='get_doctors_by_department'),
    path('book_appointment/', views.book_appointment, name='book_appointment'),
    path('checkout_payment/<int:payment_id>/', views.checkout_payment, name='checkout_payment'),
    path('reception_dashboard.html', views.reception_dashboard, name='reception_dashboard'),
    path('reception_appointments.html', views.reception_appointments, name='reception_appointments'),
    path('reception_patients.html', views.reception_patients, name='reception_patients'),
    path('reception_add_patient.html', views.reception_add_patient, name='reception_add_patient'),
    path('reception_emergency.html', views.reception_emergency, name='reception_emergency'),
    path('delete_emergency_case/<int:case_id>/', views.delete_emergency_case, name='delete_emergency_case'),
    path('lab_tech_dashboard.html', views.lab_tech_dashboard, name='lab_tech_dashboard'),
    path('record_lab_result/<int:request_id>/', views.record_lab_result, name='record_lab_result'),
    path('lab_test_requests.html', views.lab_test_requests, name='lab_test_requests'),
    path('lab_upload_results.html', views.lab_upload_results, name='lab_upload_results'),
    path('lab_settings.html', views.lab_settings, name='lab_settings'),

    # Admin Features
    path('admin_users.html', views.admin_users, name='admin_users'),

    path('admin_appointments.html', views.admin_appointments, name='admin_appointments'),
    path('delete_appointment/<int:appointment_id>/', views.delete_appointment, name='delete_appointment'),
    path('admin_leave_management.html', views.admin_leave_management, name='admin_leave_management'),
    path('admin_add_leave/', views.admin_add_leave, name='admin_add_leave'),
    path('admin_doctor_schedule_list.html', views.admin_doctor_schedule_list, name='admin_doctor_schedule_list'),
    path('admin_manage_schedule/<int:doctor_id>/', views.admin_manage_schedule, name='admin_manage_schedule'),
    path('delete_schedule_slot/<int:schedule_id>/', views.delete_schedule_slot, name='delete_schedule_slot'),
    path('admin_reports.html', views.admin_reports, name='admin_reports'),
    path('export_users_csv/', views.export_users_csv, name='export_users_csv'),
    path('export_finance_csv/', views.export_finance_csv, name='export_finance_csv'),
    path('admin_backup.html', views.admin_backup, name='admin_backup'),
    path('delete_backup/<str:backup_name>/', views.delete_backup, name='delete_backup'),
    path('admin_settings.html', views.admin_settings, name='admin_settings'),
    path('add_doctor/', views.add_doctor, name='add_doctor'),
    path('edit_doctor/<int:doctor_id>/', views.edit_doctor, name='edit_doctor'),
    path('edit_patient/<int:patient_id>/', views.edit_patient, name='edit_patient'),
    path('edit_lab_tech/<int:tech_id>/', views.edit_lab_tech, name='edit_lab_tech'),
    path('edit_staff/<int:staff_id>/', views.edit_staff, name='edit_staff'),
    path('user_management/toggle_status/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),
    path('settings/backup/download/', views.admin_download_backup, name='admin_download_backup'),
    path('delete_user/<int:user_id>/', views.delete_user, name='delete_user'),
    
    # Doctor Features
    path('doctor_appointments.html', views.doctor_appointments, name='doctor_appointments'),
    path('update_appointment_status/<int:appointment_id>/', views.update_appointment_status, name='update_appointment_status'),
    path('doctor_patients.html', views.doctor_patients, name='doctor_patients'),
    path('doctor_patient_details/<int:patient_id>/', views.doctor_patient_details, name='doctor_patient_details'),
    path('doctor_prescriptions.html', views.doctor_prescriptions, name='doctor_prescriptions'),
    path('add_prescription/', views.add_prescription, name='add_prescription'),
    path('doctor_lab_reports.html', views.doctor_lab_reports, name='doctor_lab_reports'),
    path('add_lab_request/', views.add_lab_request, name='add_lab_request'),
    path('doctor_leave_request.html', views.doctor_leave_request, name='doctor_leave_request'),
    path('contact_us/', views.contact_us, name='contact_us'),
    path('reception_messages.html', views.reception_messages, name='reception_messages'),
    
    # New Emergency Dashboards
    path('doctor_emergency.html', views.doctor_emergency, name='doctor_emergency'),
    path('admin_emergency.html', views.admin_emergency, name='admin_emergency'),
    path('admin_emergency_analysis_pdf/', views.admin_emergency_analysis_pdf, name='admin_emergency_analysis_pdf'),
]

