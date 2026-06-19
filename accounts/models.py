from django.contrib.auth.models import AbstractUser
from django.db import models

class Role(models.TextChoices):
    ICT_MANAGER = 'ict_manager', 'ICT Manager'
    REGISTRAR   = 'registrar',   'Registrar Office'
    HOSPITAL    = 'hospital',    'Hospital'
    DEAN        = 'dean',        'Dean of Students'
    STUDENT     = 'student',     'Student'
    STAFF       = 'staff',       'Staff'

class User(AbstractUser):
    """Custom user — role controls what they can do across the app."""
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
    phone = models.CharField(max_length=20, blank=True)

    def is_ict_manager(self): return self.role == Role.ICT_MANAGER
    def can_scan(self):       return self.role in {Role.ICT_MANAGER, Role.REGISTRAR, Role.HOSPITAL, Role.DEAN}
    def can_crud(self):       return self.role == Role.ICT_MANAGER

    def __str__(self): return f"{self.username} ({self.get_role_display()})"
