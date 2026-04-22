from __future__ import annotations

from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.common.permissions import IsAdmin, IsAdminOrDispatcher

from .constants import Role
from .models import Skill, Technician, User
from .serializers import (
    RoleAwareTokenObtainPairSerializer,
    SkillSerializer,
    TechnicianSerializer,
    UserRegisterSerializer,
    UserSerializer,
)


class LoginView(TokenObtainPairView):
    serializer_class = RoleAwareTokenObtainPairSerializer
    permission_classes = (AllowAny,)
    throttle_scope = "auth"


class RegisterView(
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = UserRegisterSerializer
    permission_classes = (AllowAny,)
    throttle_scope = "auth"
    queryset = User.objects.all()


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("email")
    serializer_class = UserSerializer
    filterset_fields = {"role": ["exact"], "is_active": ["exact"]}
    search_fields = ("email", "first_name", "last_name")
    ordering_fields = ("email", "created_at")
    throttle_scope = "read"

    def get_permissions(self):
        if self.action in {"list", "retrieve", "me", "update_me"}:
            return [IsAuthenticated()]
        return [IsAdmin()]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.is_authenticated and user.role == Role.ADMIN:
            return qs
        if user.is_authenticated:
            return qs.filter(pk=user.pk)
        return qs.none()

    @action(detail=False, methods=["get", "patch"], url_path="me")
    def me(self, request):
        if request.method == "GET":
            return Response(UserSerializer(request.user).data)
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


@method_decorator(vary_on_headers("Authorization"), name="list")
@method_decorator(cache_page(30), name="list")
class SkillViewSet(viewsets.ModelViewSet):
    queryset = Skill.objects.all().order_by("name")
    serializer_class = SkillSerializer
    permission_classes = (IsAuthenticated,)
    search_fields = ("name",)
    ordering_fields = ("name", "created_at")
    throttle_scope = "read"

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [IsAuthenticated()]
        return [IsAdminOrDispatcher()]


@method_decorator(vary_on_headers("Authorization"), name="list")
@method_decorator(cache_page(30), name="list")
class TechnicianViewSet(viewsets.ModelViewSet):
    queryset = (
        Technician.objects.select_related("user").prefetch_related("skills").order_by("employee_code")
    )
    serializer_class = TechnicianSerializer
    filterset_fields = {"available": ["exact"], "skills": ["exact"]}
    search_fields = ("employee_code", "user__email", "user__first_name", "user__last_name")
    ordering_fields = ("employee_code", "hourly_rate", "created_at")
    throttle_scope = "read"

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [IsAuthenticated()]
        return [IsAdminOrDispatcher()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_authenticated and user.role in {Role.ADMIN, Role.DISPATCHER}:
            return qs
        if user.is_authenticated and user.role == Role.TECHNICIAN:
            return qs.filter(user=user)
        return qs.none()
