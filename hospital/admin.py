from django.contrib import admin
from .models import *

# Register your models here.

class DoctorScheduleInline(admin.TabularInline):
    model = DoctorSchedule
    extra = 7

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'department', 'is_emergency_doctor', 'slot_duration')
    search_fields = ('full_name',)
    inlines = [DoctorScheduleInline]

@admin.register(DoctorLeave)
class DoctorLeaveAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'leave_date', 'status', 'reason', 'created_at')
    list_filter = ('status', 'leave_date')
    actions = ['approve_leave']

    def approve_leave(self, request, queryset):
        for leave in queryset:
            leave.status = 'Approved'
            leave.save()
            # Trigger cancellation logic
            self.cancel_appointments(leave)
        self.message_user(request, "Selected leaves approved and conflicting appointments cancelled.")
        
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if obj.status == 'Approved':
            self.cancel_appointments(obj)

    def cancel_appointments(self, leave_obj):
        conflicts = Appointment.objects.filter(
            doctor=leave_obj.doctor,
            appointment_date=leave_obj.leave_date,
            status__in=['Scheduled', 'Checked In']
        )
        count = conflicts.count()
        if count > 0:
            conflicts.update(status='Cancelled')
            # In a real system, we would email the patients here

admin.site.register(User)
admin.site.register(Department)
admin.site.register(Patient)
admin.site.register(Appointment)
admin.site.register(Staff)
admin.site.register(LabTechnician)
admin.site.register(Prescription)
admin.site.register(LabRequest)
admin.site.register(LabResult)
admin.site.register(Payment)
admin.site.register(ContactMessage)
admin.site.register(EmergencyCase)
admin.site.register(PatientHistory)
admin.site.register(LoginHistory)
