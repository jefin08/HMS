from django.db.models.signals import post_save
from django.dispatch import receiver
# Signals removed as Notification model is deprecated.
# Emergency notifications are now handled directly via EmergencyCase table state.
