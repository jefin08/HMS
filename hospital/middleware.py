from django.shortcuts import redirect
from django.urls import reverse
from .models import SystemSettings, User

class MaintenanceModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info
        
        # Allow static files
        if path.startswith('/static/') or path.startswith('/media/'):
            return self.get_response(request)

        # Get Settings (Safe retrieval)
        try:
            settings = SystemSettings.objects.first()
            maintenance_mode = settings.maintenance_mode if settings else False
        except:
            # Database might not be ready during migrations
            maintenance_mode = False

        if maintenance_mode:
            try:
                maintenance_url = reverse('maintenance')
                login_url = reverse('login')
                logout_url = reverse('logout')
            except:
                # URL conf not ready
                return self.get_response(request)

            # If already on maintenance page, allow
            if path == maintenance_url:
                return self.get_response(request)

            # Check if user is Admin
            user_id = request.session.get('user_id')
            is_admin = False
            if user_id:
                try:
                    user = User.objects.get(user_id=user_id)
                    if user.role_type == 'Admin':
                        is_admin = True
                except User.DoesNotExist:
                    pass

            # Allow Admins
            if is_admin:
                return self.get_response(request)

            # Allow Login/Logout flows so Admins can get init
            # Check if path starts with login_url to handle potential query params or slashes issues, though exact match is safer for security
            if path == login_url or path == logout_url:
                return self.get_response(request)

            # Redirect everyone else to maintenance
            return redirect('maintenance')

        # If Maintenance Mode is OFF, but user tries to access /maintenance/, redirect to home?
        # Only if we want to be strict. For now, leaving it accessible is fine, or:
        try:
            if path == reverse('maintenance') and not maintenance_mode:
                 return redirect('home')
        except:
            pass

        return self.get_response(request)
