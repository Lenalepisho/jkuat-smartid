from django.contrib import admin
from .models import StudentID, StaffID, ScanLog

@admin.register(StudentID)
class StudentIDAdmin(admin.ModelAdmin):
    list_display = ('reg_number', 'full_name', 'course', 'year_of_study', 'valid_until')
    search_fields = ('reg_number', 'full_name', 'national_id')

@admin.register(StaffID)
class StaffIDAdmin(admin.ModelAdmin):
    list_display = ('pf_number', 'full_name', 'department')
    search_fields = ('pf_number', 'full_name', 'national_id')

@admin.register(ScanLog)
class ScanLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'scanned_by', 'payload', 'success', 'location')
    list_filter = ('success',)
