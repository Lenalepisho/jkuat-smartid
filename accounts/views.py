from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.response import Response
from rest_framework import status, generics, permissions
from .serializers import RegisterSerializer, UserSerializer
from .models import User, Role


# ---------- HTML views (server-rendered) ----------
def login_view(request):
    """Login form — no role dropdown. Role is taken from the user record."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            # Issue / refresh DRF token alongside session
            Token.objects.get_or_create(user=user)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        data = {k: request.POST.get(k, '') for k in
                ('username', 'email', 'password', 'first_name', 'last_name', 'phone')}
        ser = RegisterSerializer(data=data)
        if ser.is_valid():
            user = ser.save()
            login(request, user)
            return redirect('dashboard')
        for field, errs in ser.errors.items():
            for e in errs: messages.error(request, f"{field}: {e}")
    return render(request, 'accounts/register.html')

def logout_view(request):
    logout(request)
    return redirect('login')


# ---------- DRF Token API views ----------
class LoginAPI(ObtainAuthToken):
    """POST {username, password} -> {token, user}"""
    permission_classes = [permissions.AllowAny]
    def post(self, request, *args, **kwargs):
        ser = self.serializer_class(data=request.data, context={'request': request})
        ser.is_valid(raise_exception=True)
        user = ser.validated_data['user']
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'user': UserSerializer(user).data})

class RegisterAPI(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer
    def create(self, request, *args, **kwargs):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = ser.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'user': UserSerializer(user).data},
                        status=status.HTTP_201_CREATED)

class MeAPI(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    def get_object(self): return self.request.user
