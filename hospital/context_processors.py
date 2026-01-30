from .models import EmergencyCase, User
from django.utils import timezone
from datetime import timedelta

def emergency_notifications(request):
    notifications = []
    user_id = request.session.get('user_id')
    
    if user_id:
        try:
            user = User.objects.get(user_id=user_id)
            # Only Admin and Doctors need these alerts per requirements
            if user.role_type in ['Admin', 'Doctor', 'Receptionist', 'Staff']: 
                cutoff_time = timezone.now() - timedelta(hours=1)
                notifications = EmergencyCase.objects.filter(
                    status='Open', 
                    triage_level__in=['Red', 'Orange'],
                    created_at__gte=cutoff_time
                ).order_by('-created_at')
        except User.DoesNotExist:
            pass
            
    return {'notifications': notifications}
