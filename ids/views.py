from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_http_methods
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsICTManager, CanScan, ReadOnlyOrICT
from accounts.models import Role
from .models import StudentID, StaffID, ScanLog
from .serializers import StudentIDSerializer, StaffIDSerializer, ScanLogSerializer
from .forms import StudentIDForm, StaffIDForm


# -------------------- HTML views --------------------
@login_required
def dashboard(request):
    ctx = {
        'students_count': StudentID.objects.count(),
        'staff_count':    StaffID.objects.count(),
        'recent_scans':   ScanLog.objects.all()[:10],
    }
    return render(request, 'ids/dashboard.html', ctx)

@login_required
def my_id(request):
    """A student or staff member views THEIR own card."""
    card = None; kind = None
    if hasattr(request.user, 'student_id'):
        card, kind = request.user.student_id, 'student'
    elif hasattr(request.user, 'staff_id'):
        card, kind = request.user.staff_id, 'staff'
    return render(request, 'ids/my_id.html', {'card': card, 'kind': kind})

def ict_required(view):
    return user_passes_test(lambda u: u.is_authenticated and u.role == Role.ICT_MANAGER)(view)

# ----- ICT Manager CRUD (server-rendered) -----
@login_required
@ict_required
def students_list(request):
    return render(request, 'ids/students_list.html', {'objects': StudentID.objects.all()})

@login_required
@ict_required
def student_create(request):
    form = StudentIDForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        form.save(); return redirect('students_list')
    return render(request, 'ids/student_form.html', {'form': form, 'title': 'New Student ID'})

@login_required
@ict_required
def student_update(request, pk):
    obj = get_object_or_404(StudentID, pk=pk)
    form = StudentIDForm(request.POST or None, request.FILES or None, instance=obj)
    if form.is_valid():
        form.save(); return redirect('students_list')
    return render(request, 'ids/student_form.html', {'form': form, 'title': 'Edit Student ID'})

@login_required
@ict_required
def student_delete(request, pk):
    obj = get_object_or_404(StudentID, pk=pk)
    if request.method == 'POST':
        obj.delete(); return redirect('students_list')
    return render(request, 'ids/confirm_delete.html', {'object': obj})

@login_required
@ict_required
def staff_list(request):
    return render(request, 'ids/staff_list.html', {'objects': StaffID.objects.all()})

@login_required
@ict_required
def staff_create(request):
    form = StaffIDForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        form.save(); return redirect('staff_list')
    return render(request, 'ids/staff_form.html', {'form': form, 'title': 'New Staff ID'})

@login_required
@ict_required
def staff_update(request, pk):
    obj = get_object_or_404(StaffID, pk=pk)
    form = StaffIDForm(request.POST or None, request.FILES or None, instance=obj)
    if form.is_valid():
        form.save(); return redirect('staff_list')
    return render(request, 'ids/staff_form.html', {'form': form, 'title': 'Edit Staff ID'})

@login_required
@ict_required
def staff_delete(request, pk):
    obj = get_object_or_404(StaffID, pk=pk)
    if request.method == 'POST':
        obj.delete(); return redirect('staff_list')
    return render(request, 'ids/confirm_delete.html', {'object': obj})


@login_required
def scanner(request):
    """QR scanner page — uses html5-qrcode in the browser to read the QR,
    then POSTs the payload to /api/scan/ which returns the card data."""
    if not request.user.can_scan():
        return HttpResponseForbidden("Your role cannot scan IDs.")
    return render(request, 'ids/scanner.html')


# -------------------- API (Token-auth protected) --------------------
class StudentIDViewSet(viewsets.ModelViewSet):
    queryset = StudentID.objects.all()
    serializer_class = StudentIDSerializer
    permission_classes = [IsAuthenticated, ReadOnlyOrICT]

class StaffIDViewSet(viewsets.ModelViewSet):
    queryset = StaffID.objects.all()
    serializer_class = StaffIDSerializer
    permission_classes = [IsAuthenticated, ReadOnlyOrICT]


@api_view(['POST'])
@permission_classes([IsAuthenticated, CanScan])
def scan_qr(request):
    """Body: {"payload": "STUDENT:<uuid>" | "STAFF:<uuid>", "location": "Gate A"}"""
    payload  = (request.data.get('payload') or '').strip()
    location = request.data.get('location', '')
    success, data = False, None
    try:
        kind, uid = payload.split(':', 1)
        if kind == 'STUDENT':
            obj = StudentID.objects.get(uid=uid)
            data = StudentIDSerializer(obj, context={'request': request}).data
            data['kind'] = 'student'; success = True
        elif kind == 'STAFF':
            obj = StaffID.objects.get(uid=uid)
            data = StaffIDSerializer(obj, context={'request': request}).data
            data['kind'] = 'staff'; success = True
    except (ValueError, StudentID.DoesNotExist, StaffID.DoesNotExist):
        pass
    ScanLog.objects.create(scanned_by=request.user, payload=payload,
                           location=location, success=success)
    if not success:
        return Response({'detail': 'Unknown or invalid QR code.'}, status=status.HTTP_404_NOT_FOUND)
    return Response(data)
