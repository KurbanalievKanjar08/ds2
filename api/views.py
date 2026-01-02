from django.shortcuts import render
from rest_framework import viewsets, status, generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from django.db.models import Q

from .models import Project, Task
from .serializers import UserSerializer, ProjectSerializer, TaskSerializer
from .permissions import IsOwnerOrAdmin, IsAdminOrReadOnly
from .pagination import ProjectPagination, TaskPagination

User = get_user_model()

# Кастомный сериализатор для JWT токена
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['email'] = user.email
        token['username'] = user.username
        token['role'] = user.role
        return token

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

# User Views
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminOrReadOnly]
    
    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return super().get_permissions()
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return User.objects.all()
        return User.objects.filter(id=user.id)

# Project Views
class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]
    pagination_class = ProjectPagination
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Project.objects.all()
        return Project.objects.filter(owner=user)
    
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

# Task Views
class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]
    pagination_class = TaskPagination
    
    def get_queryset(self):
        user = self.request.user
        project_id = self.request.query_params.get('project_id', None)
        
        queryset = Task.objects.all()
        
        # Фильтрация по проекту
        if project_id:
            queryset = queryset.filter(project_id=project_id)
        
        # Фильтрация по правам доступа
        if user.role == 'admin':
            return queryset
        return queryset.filter(Q(owner=user) | Q(project__owner=user))
    
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
