# Understanding "The Django Way": Using Models

This guide explains **Option A**, where we define our database schema using Python code instead of raw SQL. This is the standard and most powerful way to work with Django.

---

## 1. What is "The Django Way"? (ORM)

Django uses a system called **ORM (Object-Relational Mapping)**.
*   **Object**: A Python Class (e.g., `class Patient`).
*   **Relational**: Your MySQL Database Tables.
*   **Mapping**: Django automatically translates your Python code into SQL commands.

**In simple terms:** You write Python classes, and Django writes the SQL `CREATE TABLE` commands for you.

---

## 2. How to implement it (Step-by-Step)

Instead of running your `schema_update.sql` file, you will translate that logic into `hospital/models.py`.

### Step A: Define the Models
You open `hospital/models.py` and write code like this:

```python
from django.db import models

# 1. Users Table
class User(models.Model):
    # 'id' is created automatically by Django
    ROLES = (('Doctor', 'Doctor'), ('Patient', 'Patient'), ('Admin', 'Admin'))
    
    role_type = models.CharField(max_length=50, choices=ROLES)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='Active')

    def __str__(self):
        return self.email

# 2. Departments Table
class Department(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

# 3. Doctors Table (Linked to User & Department)
class Doctor(models.Model):
    # Foreign Keys link to other models
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    
    full_name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    schedule_details = models.JSONField(null=True) # Requires MySQL 5.7+

    def __str__(self):
        return self.full_name
```

### Step B: Create the Blueprint (`makemigrations`)
Run this command in the terminal:
```bash
python manage.py makemigrations
```
**What happens here?**
Django looks at your `models.py`, sees you created `User`, `Department`, etc., and compares it to the last time you ran this. It creates a python file (a "migration") that says: *"I need to create table hospital_user, hospital_doctor..."*.

### Step C: Apply to Database (`migrate`)
Run this command:
```bash
python manage.py migrate
```
**What happens here?**
Django takes that migration file, translates it into **Raw SQL** (just like your `schema_update.sql`), and runs it against your MySQL database.

---

## 3. What is actually done in this part? (The "Why")

When you choose this method, you are doing three things:

1.  **Abstraction**: You stop worrying about specific SQL syntax (e.g., `VARCHAR` vs `TEXT` or `AUTO_INCREMENT`). You just use `CharField` or `TextField`, and Django handles the specific SQL dialect for MySQL (or SQLite, or PostgreSQL).
    
2.  **Version Control for Database**: The migration files (created in Step B) act like a version history (Git) for your database.
    *   *Day 1*: Create User table.
    *   *Day 10*: Add 'phone_number' to User table.
    *   Django tracks these changes so you can upgrade or downgrade your database structure easily.

3.  **Validation**: Django models come with built-in validation. If you define `email = models.EmailField()`, Django will automatically check if the input is a valid email address before saving it to the database. Your raw SQL table doesn't do that.

## Summary
*   **Raw SQL**: You manually write `CREATE TABLE`. If you need to change a column, you manually write `ALTER TABLE`.
*   **Django Models**: You change a line of Python code, run two commands, and the database updates itself magically.
