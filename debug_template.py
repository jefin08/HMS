import os
import django
from django.template import Template, Context

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hms_core.settings')
django.setup()

from hospital.models import Doctor

doctors = Doctor.objects.select_related('department').all()

template_string = """
{% for doctor in available_doctors %}
    DOCTOR: {{ doctor.full_name }}
    DEPT OBJECT: {{ doctor.department }}
    DEPT NAME: {{ doctor.department.name }}
    FILTERED: {{ doctor.department.name|default:doctor.specialization|default:'General' }}
{% endfor %}
"""

t = Template(template_string)
c = Context({'available_doctors': doctors})
print(t.render(c))
