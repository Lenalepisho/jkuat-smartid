from rest_framework import serializers
from .models import StudentID, StaffID, ScanLog

class StudentIDSerializer(serializers.ModelSerializer):
    photo_url = serializers.SerializerMethodField()
    qr_url    = serializers.SerializerMethodField()
    class Meta:
        model = StudentID
        fields = ('id','uid','full_name','reg_number','national_id','course','faculty',
                  'year_of_study','issue_date','valid_until','photo_url','qr_url')
    def get_photo_url(self, o): return o.photo.url if o.photo else None
    def get_qr_url(self, o):    return o.qr_code.url if o.qr_code else None

class StaffIDSerializer(serializers.ModelSerializer):
    photo_url = serializers.SerializerMethodField()
    qr_url    = serializers.SerializerMethodField()
    class Meta:
        model = StaffID
        fields = ('id','uid','full_name','national_id','pf_number','department',
                  'issue_date','photo_url','qr_url')
    def get_photo_url(self, o): return o.photo.url if o.photo else None
    def get_qr_url(self, o):    return o.qr_code.url if o.qr_code else None

class ScanLogSerializer(serializers.ModelSerializer):
    scanned_by_name = serializers.CharField(source='scanned_by.username', read_only=True)
    class Meta:
        model = ScanLog
        fields = ('id','scanned_by_name','payload','location','success','timestamp')
