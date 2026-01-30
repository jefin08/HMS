import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hms_core.settings')
django.setup()

from django.contrib.auth.models import User

username = 'admin'
email = 'admin@example.com'
password = 'password123'

if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username, email, password)
    print(f"Superuser created successfully. \nUsername: {username}\nPassword: {password}")
else:
    print(f"Superuser '{username}' already exists. \nPassword: {password} (if you haven't changed it).")
