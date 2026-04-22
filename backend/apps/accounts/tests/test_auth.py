"""Smoke tests — login flow, role-aware token, basic RBAC."""
from __future__ import annotations

import pytest
from rest_framework.test import APIClient

from apps.accounts.constants import Role
from apps.accounts.models import User


@pytest.fixture
def user(db):
    u = User.objects.create_user(email="u@example.com", password="pw12345678", role=Role.DISPATCHER)
    return u


@pytest.fixture
def api():
    return APIClient()


@pytest.mark.django_db
def test_login_issues_jwt_with_role(api, user):
    resp = api.post("/api/v1/auth/login/", {"email": user.email, "password": "pw12345678"}, format="json")
    assert resp.status_code == 200, resp.content
    body = resp.json()
    assert "access" in body and "refresh" in body
    assert body["user"]["role"] == Role.DISPATCHER


@pytest.mark.django_db
def test_me_endpoint_requires_auth(api):
    resp = api.get("/api/v1/users/me/")
    assert resp.status_code == 401


@pytest.mark.django_db
def test_me_endpoint_returns_current_user(api, user):
    api.force_authenticate(user)
    resp = api.get("/api/v1/users/me/")
    assert resp.status_code == 200
    assert resp.json()["email"] == user.email
