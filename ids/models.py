import uuid, io, qrcode
from django.conf import settings
from django.db import models
from django.core.files.base import ContentFile

def _qr_for(payload: str) -> ContentFile:
    img = qrcode.make(payload)
    buf = io.BytesIO(); img.save(buf, format='PNG')
    return ContentFile(buf.getvalue(), name=f'{uuid.uuid4().hex}.png')


class StudentID(models.Model):
    user        = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_id')
    full_name   = models.CharField(max_length=120)
    reg_number  = models.CharField(max_length=40, unique=True)   # e.g. SCT211-0001/2024
    national_id = models.CharField(max_length=20)
    course      = models.CharField(max_length=120)
    faculty     = models.CharField(max_length=120)
    year_of_study = models.PositiveSmallIntegerField(default=1)
    photo       = models.ImageField(upload_to='students/photos/')
    issue_date  = models.DateField(auto_now_add=True)
    valid_until = models.DateField()                              # students DO expire
    uid         = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    qr_code     = models.ImageField(upload_to='students/qr/', blank=True)

    def save(self, *args, **kwargs):
        if not self.qr_code:
            self.qr_code = _qr_for(f'STUDENT:{self.uid}')
        super().save(*args, **kwargs)

    def __str__(self): return f"{self.reg_number} — {self.full_name}"


class StaffID(models.Model):
    user        = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='staff_id')
    full_name   = models.CharField(max_length=120)
    national_id = models.CharField(max_length=20)
    pf_number   = models.CharField(max_length=40, unique=True)
    department  = models.CharField(max_length=120)
    photo       = models.ImageField(upload_to='staff/photos/')
    issue_date  = models.DateField(auto_now_add=True)
    # Staff ID has NO validity date (per requirements)
    uid         = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    qr_code     = models.ImageField(upload_to='staff/qr/', blank=True)

    def save(self, *args, **kwargs):
        if not self.qr_code:
            self.qr_code = _qr_for(f'STAFF:{self.uid}')
        super().save(*args, **kwargs)

    def __str__(self): return f"{self.pf_number} — {self.full_name}"


class ScanLog(models.Model):
    """Audit trail: who scanned which ID, when, where."""
    scanned_by  = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    payload     = models.CharField(max_length=120)   # e.g. STUDENT:<uuid>
    location    = models.CharField(max_length=120, blank=True)
    success     = models.BooleanField(default=True)
    timestamp   = models.DateTimeField(auto_now_add=True)

    class Meta: ordering = ['-timestamp']
