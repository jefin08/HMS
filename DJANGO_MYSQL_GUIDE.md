# How to Integreate Django with MySQL for your HMS

This guide explains how to turn your current static HTML/CSS/JS prototype into a dynamic web application using Python Django and MySQL.

## Prerequisites
1.  **Python** installed (3.8 or higher).
2.  **MySQL Server** installed and running.
3.  **MySQL Database Created**:
    run this command in your mysql terminal:
    ```sql
    CREATE DATABASE hms_db;
    ```

---

## Step 1: Set Up the Project Environment

1.  **Open your terminal** in `c:\Users\jefin\Desktop\HMS`.
2.  **Create a virtual environment** to keep dependencies isolated:
    ```bash
    python -m venv venv
    ```
3.  **Activate the virtual environment**:
    ```bash
    .\venv\Scripts\activate
    ```
4.  **Install Django and the MySQL driver**:
    ```bash
    pip install django mysqlclient
    ```
    *(Note: If `mysqlclient` fails to install, try `pip install pymysql` and add a special init script, but `mysqlclient` is preferred/faster.)*

---

## Step 2: Initialize the Django Project

1.  **Start the project** (let's call it `hms_core`):
    ```bash
    django-admin startproject hms_core .
    ```
    *(The `.` at the end installs it in the current folder, keeping your files organized).*

2.  **Create an app** for the main logic (e.g., `hospital`):
    ```bash
    python manage.py startapp hospital
    ```

---

## Step 3: Configure MySQL in Django

Open `hms_core/settings.py` and find the `DATABASES` section. Replace it with:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'hms_db',      # The name of the DB you created in MySQL
        'USER': 'root',        # Your MySQL username
        'PASSWORD': 'password',# Your MySQL password
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

---

## Step 4: Connecting Your Schema

Since you already have a `schema_update.sql`, you have two options:

### Option A: The "Django Way" (Recommended)
You define your tables as **Django Models** in `hospital/models.py`. Django then creates the tables for you. This is better for long-term maintenance.
*   You would delete your current SQL tables.
*   Write Python classes for `Doctor`, `Patient`, etc.
*   Run `python manage.py makemigrations` and `python manage.py migrate`.

### Option B: Use Your Existing SQL
If you really want to use your exact SQL file:
1.  Run your `schema_update.sql` in MySQL Workbench or CLI to create the tables.
2.  Have Django "inspect" your database to automatically generate the python code:
    ```bash
    python manage.py inspectdb > hospital/models.py
    ```
3.  This creates the models for you automatically!

---

## Step 5: "Create a Page" (Rendering your HTML)

To show your `index.html` using Django:

1.  **Move Templates**: Create a folder `templates` inside the `hospital` app. Move your `index.html` there.
    *   Path: `hospital/templates/index.html`
2.  **Move Static Files**: Create a folder `static` inside `hospital`. Move `css`, `js`, and `images` folders there.
    *   Path: `hospital/static/css/...`
3.  **Create a View**:
    In `hospital/views.py`:
    ```python
    from django.shortcuts import render

    def home(request):
        return render(request, 'index.html')
    ```
4.  **Define the URL**:
    Create `hospital/urls.py`:
    ```python
    from django.urls import path
    from . import views

    urlpatterns = [
        path('', views.home, name='home'),
    ]
    ```
    Then connect this to the main project `hms_core/urls.py`.

5.  **Fix Static Links**: In your HTML, you must change `<link href="style.css">` to use Django's tag `{%% load static %%}` and `<link href="{%% static 'css/style.css' %%}">`.

---

## Summary Command List
If you want to proceed, I can run these commands for you to set up the skeleton. Just let me know!
