from __future__ import annotations

from django.contrib.auth.password_validation import validate_password
from django.utils.crypto import get_random_string
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .constants import Role
from .models import Skill, Technician, User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "phone", "role", "is_active", "created_at")
        read_only_fields = ("id", "is_active", "created_at")


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "phone", "password")
        read_only_fields = ("id",)

    def create(self, validated_data):
        password = validated_data.pop("password")
        validated_data.setdefault("role", Role.CUSTOMER)
        user = User(**validated_data)
        user.username = validated_data["email"]
        user.set_password(password)
        user.save()
        return user


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ("id", "name", "description", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class TechnicianUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, validators=[validate_password])

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "phone", "password")
        read_only_fields = ("id",)


class TechnicianSerializer(serializers.ModelSerializer):
    """Writable-nested: accepts a nested ``user`` payload on create, and a list of skill ids."""

    user = TechnicianUserSerializer()
    skills = serializers.PrimaryKeyRelatedField(
        queryset=Skill.objects.all(), many=True, required=False
    )
    skill_details = SkillSerializer(source="skills", many=True, read_only=True)

    class Meta:
        model = Technician
        fields = (
            "id",
            "user",
            "employee_code",
            "skills",
            "skill_details",
            "hourly_rate",
            "available",
            "home_lat",
            "home_lng",
            "current_lat",
            "current_lng",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def create(self, validated_data):
        user_data = validated_data.pop("user")
        skills = validated_data.pop("skills", [])
        password = user_data.pop("password", None) or get_random_string(16)
        user = User.objects.create_user(
            email=user_data["email"],
            password=password,
            first_name=user_data.get("first_name", ""),
            last_name=user_data.get("last_name", ""),
            phone=user_data.get("phone", ""),
            role=Role.TECHNICIAN,
        )
        technician = Technician.objects.create(user=user, **validated_data)
        if skills:
            technician.skills.set(skills)
        return technician

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", None)
        skills = validated_data.pop("skills", None)
        if user_data:
            password = user_data.pop("password", None)
            for attr, value in user_data.items():
                setattr(instance.user, attr, value)
            if password:
                instance.user.set_password(password)
            instance.user.save()
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if skills is not None:
            instance.skills.set(skills)
        return instance


class RoleAwareTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Adds the user's role and email to the JWT payload so the frontend can route on it."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["email"] = user.email
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data
