# ================================================================
# DJANGO PROJECT - INSTALLATION AND SETUP COMMANDS
# ================================================================
#
# CREATE VIRTUAL ENVIRONMENT:
# python -m venv venv
#
# ACTIVATE VIRTUAL ENVIRONMENT (WINDOWS POWERSHELL):
# .\venv\Scripts\Activate.ps1
#
# INSTALL DJANGO:
# pip install django
#
# INSTALL IMPORTANT DJANGO PACKAGES:
# pip install djangorestframework djangorestframework-simplejwt django-cors-headers python-dotenv
#
# CREATE DJANGO PROJECT IN CURRENT FOLDER:
# django-admin startproject config .
#
# CREATE DJANGO APP:
# python manage.py startapp employee
#
# CHECK PROJECT FOR ERRORS:
# python manage.py check
#
# CREATE MIGRATION FILES:
# python manage.py makemigrations
#
# APPLY MIGRATIONS:
# python manage.py migrate
#
# CREATE ADMIN USER:
# python manage.py createsuperuser
#
# START DJANGO SERVER:
# python manage.py runserver
#
# START SERVER ON A CUSTOM PORT:
# python manage.py runserver 8001
#
# SHOW ALL MIGRATIONS:
# python manage.py showmigrations
#
# OPEN DJANGO SHELL:
# python manage.py shell
#
# COLLECT STATIC FILES (PRODUCTION):
# python manage.py collectstatic
#
# SAVE INSTALLED PACKAGES:
# pip freeze > requirements.txt
#
# INSTALL PACKAGES FROM REQUIREMENTS:
# pip install -r requirements.txt
#
#
# ================================================================
# FILE: employee/managers.py
# ================================================================
# from django.contrib.auth.base_user import BaseUserManager
#
#
# class UserManager(BaseUserManager):
#     def create_user(self, email, password=None, **extra_fields):
#         if not email:
#             raise ValueError("Email is required")
#
#         email = self.normalize_email(email)
#         user = self.model(email=email, **extra_fields)
#         user.set_password(password)
#         user.save(using=self._db)
#
#         return user
#
#     def create_superuser(self, email, password=None, **extra_fields):
#         extra_fields.setdefault("is_staff", True)
#         extra_fields.setdefault("is_superuser", True)
#         extra_fields.setdefault("is_active", True)
#
#         if extra_fields.get("is_staff") is not True:
#             raise ValueError("Superuser must have is_staff=True")
#
#         if extra_fields.get("is_superuser") is not True:
#             raise ValueError("Superuser must have is_superuser=True")
#
#         return self.create_user(email, password, **extra_fields)
#
#
# ================================================================
# FILE: employee/models.py
# ================================================================
# from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
# from django.db import models
# from .managers import UserManager
#
#
# class User(AbstractBaseUser, PermissionsMixin):
#     email = models.EmailField(unique=True)
#     name = models.CharField(max_length=100)
#     is_active = models.BooleanField(default=True)
#     is_staff = models.BooleanField(default=False)
#     date_joined = models.DateTimeField(auto_now_add=True)
#
#     objects = UserManager()
#
#     USERNAME_FIELD = "email"
#     REQUIRED_FIELDS = ["name"]
#
#     def __str__(self):
#         return self.email
#
#
# class Employee(models.Model):
#     name = models.CharField(max_length=100)
#     email = models.EmailField(unique=True)
#     department = models.CharField(max_length=100)
#     created_at = models.DateTimeField(auto_now_add=True)
#
#     def __str__(self):
#         return self.name
#
#
# ================================================================
# FILE: employee/serializers.py
# ================================================================
# from rest_framework import serializers
# from .models import User, Employee
#
#
# class RegisterSerializer(serializers.ModelSerializer):
#     password = serializers.CharField(write_only=True)
#
#     class Meta:
#         model = User
#         fields = ["id", "name", "email", "password"]
#
#     def create(self, validated_data):
#         password = validated_data.pop("password")
#         user = User.objects.create_user(
#             password=password,
#             **validated_data
#         )
#
#         return user
#
#
# class LoginSerializer(serializers.Serializer):
#     email = serializers.EmailField()
#     password = serializers.CharField(write_only=True)
#
#
# class EmployeeSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Employee
#         fields = "__all__"
#
#
# ================================================================
# FILE: employee/views.py
# ================================================================
# from django.contrib.auth import authenticate
# from django.shortcuts import get_object_or_404
# from rest_framework import status
# from rest_framework.permissions import AllowAny, IsAuthenticated
# from rest_framework.response import Response
# from rest_framework.views import APIView
# from rest_framework_simplejwt.tokens import RefreshToken
# from .models import Employee
# from .serializers import (
#     RegisterSerializer,
#     LoginSerializer,
#     EmployeeSerializer
# )
#
#
# class RegisterView(APIView):
#     permission_classes = [AllowAny]
#
#     def post(self, request):
#         serializer = RegisterSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#
#         return Response(
#             {"message": "user registered successfully"},
#             status=status.HTTP_201_CREATED
#         )
#
#
# class LoginView(APIView):
#     permission_classes = [AllowAny]
#
#     def post(self, request):
#         serializer = LoginSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#
#         user = authenticate(
#             email=serializer.validated_data["email"],
#             password=serializer.validated_data["password"]
#         )
#
#         if not user:
#             return Response(
#                 {"message": "invalid credentials"},
#                 status=status.HTTP_401_UNAUTHORIZED
#             )
#
#         refresh = RefreshToken.for_user(user)
#
#         return Response({
#             "message": "login successful",
#             "access": str(refresh.access_token),
#             "refresh": str(refresh)
#         })
#
#
# class EmployeeListCreateView(APIView):
#     permission_classes = [IsAuthenticated]
#
#     def get(self, request):
#         employees = Employee.objects.all()
#         serializer = EmployeeSerializer(employees, many=True)
#
#         return Response(serializer.data)
#
#     def post(self, request):
#         serializer = EmployeeSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#
#         return Response(
#             serializer.data,
#             status=status.HTTP_201_CREATED
#         )
#
#
# class EmployeeDetailView(APIView):
#     permission_classes = [IsAuthenticated]
#
#     def get(self, request, employee_id):
#         employee = get_object_or_404(Employee, id=employee_id)
#         serializer = EmployeeSerializer(employee)
#
#         return Response(serializer.data)
#
#     def put(self, request, employee_id):
#         employee = get_object_or_404(Employee, id=employee_id)
#         serializer = EmployeeSerializer(
#             employee,
#             data=request.data
#         )
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#
#         return Response(serializer.data)
#
#     def delete(self, request, employee_id):
#         employee = get_object_or_404(Employee, id=employee_id)
#         employee.delete()
#
#         return Response(
#             {"message": "employee deleted successfully"},
#             status=status.HTTP_200_OK
#         )
#
#
# ================================================================
# FILE: employee/urls.py
# ================================================================
# from django.urls import path
# from rest_framework_simplejwt.views import TokenRefreshView
# from .views import (
#     RegisterView,
#     LoginView,
#     EmployeeListCreateView,
#     EmployeeDetailView
# )
#
#
# urlpatterns = [
#     path("register/", RegisterView.as_view(), name="register"),
#     path("login/", LoginView.as_view(), name="login"),
#     path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
#
#     path("employees/", EmployeeListCreateView.as_view(), name="employee_list_create"),
#     path("employees/<int:employee_id>/", EmployeeDetailView.as_view(), name="employee_detail"),
# ]
#
#
# ================================================================
# FILE: config/urls.py
# ================================================================
# from django.contrib import admin
# from django.urls import include, path
#
#
# urlpatterns = [
#     path("admin/", admin.site.urls),
#     path("api/", include("employee.urls")),
# ]
#
#
# ================================================================
# FILE: employee/signals.py
# ================================================================
# from django.db.models.signals import post_save
# from django.dispatch import receiver
# from .models import User
#
#
# @receiver(post_save, sender=User)
# def user_created_signal(sender, instance, created, **kwargs):
#     if created:
#         print(f"New user registered: {instance.email}")
#
#
# ================================================================
# FILE: employee/middleware.py
# ================================================================
# class RequestLogMiddleware:
#     def __init__(self, get_response):
#         self.get_response = get_response
#
#     def __call__(self, request):
#         print(f"Request: {request.method} {request.path}")
#
#         response = self.get_response(request)
#
#         print(f"Response status: {response.status_code}")
#
#         return response
#
#
# ================================================================
# FILE: employee/apps.py
# ================================================================
# from django.apps import AppConfig
#
#
# class EmployeeConfig(AppConfig):
#     default_auto_field = "django.db.models.BigAutoField"
#     name = "employee"
#
#     def ready(self):
#         import employee.signals
#
#
# ================================================================
# FILE: config/settings.py (ADD THESE SETTINGS)
# ================================================================
# INSTALLED_APPS = [
#     "django.contrib.admin",
#     "django.contrib.auth",
#     "django.contrib.contenttypes",
#     "django.contrib.sessions",
#     "django.contrib.messages",
#     "django.contrib.staticfiles",
#
#     "rest_framework",
#     "corsheaders",
#     "employee.apps.EmployeeConfig",
# ]
#
#
# AUTH_USER_MODEL = "employee.User"
#
#
# REST_FRAMEWORK = {
#     "DEFAULT_AUTHENTICATION_CLASSES": (
#         "rest_framework_simplejwt.authentication.JWTAuthentication",
#     ),
# }
#
#
# MIDDLEWARE = [
#     "django.middleware.security.SecurityMiddleware",
#     "django.contrib.sessions.middleware.SessionMiddleware",
#     "corsheaders.middleware.CorsMiddleware",
#     "django.middleware.common.CommonMiddleware",
#     "django.middleware.csrf.CsrfViewMiddleware",
#     "django.contrib.auth.middleware.AuthenticationMiddleware",
#     "django.contrib.messages.middleware.MessageMiddleware",
#     "django.middleware.clickjacking.XFrameOptionsMiddleware",
#
#     "employee.middleware.RequestLogMiddleware",
# ]
