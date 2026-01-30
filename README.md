# BetaCMS Hospital Management System (HMS)

A robust and feature-rich Hospital Management System built with Django, designed to streamline hospital operations including patient management, doctor scheduling, appointments, lab requests, and emergency handling.

## 🚀 Features

### Core Modules
- **User Roles & Authentication**: Secure login for Admins, Doctors, Patients, Lab Technicians, and Staff.
- **Dashboard**: Role-specific dashboards for efficient management.

### 🏥 Clinical & Management
- **Appointments**: Schedule, reschedule, and manage patient appointments with priority levels.
- **Doctor Management**: Manage specialized profiles, departments, and weekly schedules.
- **Patient Records**: Comprehensive patient profiles, medical history, and timeline.
- **Emergency Module**: Immediate triage, vitals tracking, and case management (Red/Orange/Yellow/Green codes).
- **Prescriptions**: Digital prescription management linked to appointments.

### 🔬 Laboratory & Diagnostics
- **Lab Requests**: Doctors can issue lab tests.
- **Lab Reports**: Technicians can upload and manage test results.

### 💰 Billing & Admin
- **Billing System**: Invoice generation and payment tracking.
- **Leave Management**: Doctor leave requests and approval workflow.
- **System Settings**: Configurable hospital details, maintenance mode, and registration controls.

### 🔔 Notifications & Communication
- **Alerts**: Emergency notifications and status updates.
- **Contact Messages**: Public contact form integration.

## 🛠 Tech Stack

- **Backend Framework**: Django 5.2
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap
- **Authentication**: Native Django Auth

## ⚙️ Installation & Setup

1.  **Clone the Repository**
    ```bash
    git clone <repository-url>
    cd HMS
    ```

2.  **Create & Activate Virtual Environment**
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    Ensure you have the necessary packages installed. If `requirements.txt` is missing, install the core dependencies:
    ```bash
    pip install django mysqlclient
    ```

4.  **Database Configuration**
    Update `hms_core/settings.py` with your MySQL credentials:
    ```python
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': 'hms_db',
            'USER': 'your_username',
            'PASSWORD': 'your_password',
            'HOST': 'localhost',
            'PORT': '3306',
        }
    }
    ```

5.  **Apply Migrations**
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```

6.  **Create Superuser**
    ```bash
    python manage.py createsuperuser
    ```

7.  **Run the Server**
    ```bash
    python manage.py runserver
    ```

## 📂 Project Structure

- `hms_core/`: Project configuration and settings.
- `hospital/`: Main application logic (Models, Views, URLs).
- `notifications/`: Notification system.
- `templates/`: HTML templates for the UI.
- `static/`: Static files (CSS, JS, Images).
- `media/`: User-uploaded content (Lab reports, etc.).

## 🔮 Future Roadmap

- **Smart E-Prescriptions**: Auto-check for drug interactions.
- **Video Consultations**: Integrated telemedicine.
- **Predictive Analytics**: Forecasting patient volume.
- **IoT Integration**: Wearable monitoring.

---
*Created for BetaCMS*
