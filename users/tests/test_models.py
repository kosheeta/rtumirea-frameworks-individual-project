"""Пользовательская модель"""
import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError

from conftest import PASSWORD
from users.models import User


def test_auth_user_model_is_custom():
    assert get_user_model() is User


def test_password_is_hashed(user):
    assert user.password != PASSWORD
    assert user.check_password(PASSWORD)


def test_str_and_url(user):
    assert str(user) == "Иванова Анна"
    assert user.get_absolute_url() == f"/users/{user.pk}/"


def test_str_without_name(db):
    user = User.objects.create_user(
        username="noname", email="noname@example.com", password=PASSWORD
    )
    assert str(user) == "noname"


def test_email_unique(user):
    with pytest.raises(IntegrityError):
        User.objects.create_user(
            username="anna2", name="Анна", email="anna@example.com"
        )


def test_moderator_flag(user, moderator):
    assert not user.is_moderator()
    assert moderator.is_moderator()
    assert moderator.groups.filter(name="Модераторы").exists()
