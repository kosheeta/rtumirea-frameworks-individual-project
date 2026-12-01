"""Тесты пользователей: регистрация, вход, профиль, права"""
import pytest
from django.contrib.auth.models import Group
from django.core import mail
from django.core.management import call_command
from django.urls import reverse

from researches.models import Research
from sources.models import Source
from users.models import User


@pytest.fixture
def data(db):
    anna = User.objects.create_user(
        username="anna", name="Иванова Анна", email="anna@example.com",
        password="Secret-pass-123",
    )
    ivan = User.objects.create_user(
        username="ivan", name="Петров Иван", email="ivan@example.com",
        password="Secret-pass-123",
    )
    research = Research.objects.create(user=anna, title="Анализ данных")
    source = Source.objects.create(
        research=research, user=anna, author="Иванов И. И.",
        title="Методы анализа", year=2022,
    )
    return {"anna": anna, "ivan": ivan, "research": research,
            "source": source}


def test_register(client, db):
    """Регистрация создаёт пользователя с хешированным паролем"""
    response = client.post(reverse("users:register"), {
        "username": "masha",
        "name": "Соколова Мария",
        "email": "Masha@Example.com",
        "password1": "Very-strong-123",
        "password2": "Very-strong-123",
    })
    assert response.url == reverse("users:register_done")
    user = User.objects.get(username="masha")
    assert user.email == "masha@example.com"
    assert user.check_password("Very-strong-123")


def test_register_duplicate_email(client, data):
    """Email должен быть уникальным"""
    response = client.post(reverse("users:register"), {
        "username": "anna2", "name": "Анна", "email": "ANNA@example.com",
        "password1": "Very-strong-123", "password2": "Very-strong-123",
    })
    assert "email" in response.context["form"].errors


def test_login_and_logout(client, data):
    """Вход по логину и паролю, выход через POST"""
    response = client.post(reverse("users:login"), {
        "username": "anna", "password": "Secret-pass-123",
    })
    assert response.url == reverse("homepage:index")
    assert client.get(reverse("users:profile")).status_code == 200
    client.post(reverse("users:logout"))
    response = client.get(reverse("users:profile"))
    assert response.url.startswith(reverse("users:login"))


def test_user_without_password_cannot_login(client, db):
    """Импортированный пользователь без пароля получает подсказку"""
    user = User.objects.create(
        username="old", name="Старый", email="old@example.com"
    )
    user.set_unusable_password()
    user.save()
    response = client.post(reverse("users:login"), {
        "username": "old", "password": "",
    })
    assert response.status_code == 200


def test_anonymous_redirected_to_login(client, data):
    """Без входа создавать и править нельзя"""
    for url in (
        reverse("sources:create"),
        reverse("researches:create"),
        reverse("sources:edit", args=[data["source"].pk]),
    ):
        response = client.get(url)
        assert response.status_code == 302
        assert response.url.startswith(reverse("users:login"))
    # смотреть списки можно всем
    assert client.get(reverse("sources:list")).status_code == 200


def test_owner_set_from_request(client, data):
    """Владелец исследования берётся из request.user"""
    client.force_login(data["ivan"])
    client.post(reverse("researches:create"), {
        "title": "Веб-фреймворки", "slug": "", "description": "",
    })
    assert Research.objects.get(title="Веб-фреймворки").user == data["ivan"]


def test_other_user_gets_403(client, data):
    """Чужой источник нельзя изменить, исключить или удалить"""
    source = data["source"]
    client.force_login(data["ivan"])
    assert client.get(
        reverse("sources:edit", args=[source.pk])
    ).status_code == 403
    assert client.post(
        reverse("sources:exclude", args=[source.pk])
    ).status_code == 403
    assert client.post(
        reverse("sources:delete", args=[source.pk])
    ).status_code == 403
    assert client.get(
        reverse("researches:edit", args=[data["research"].slug])
    ).status_code == 403
    assert Source.objects.filter(pk=source.pk).exists()


def test_research_choice_limited_to_own(client, data):
    """В форме источника можно выбрать только свои исследования"""
    client.force_login(data["ivan"])
    form = client.get(reverse("sources:create")).context["form"]
    assert list(form.fields["research"].queryset) == []


def test_moderator_can_edit(client, data):
    """Группа «Модераторы» даёт право менять любые источники"""
    call_command("create_moderators", "ivan")
    ivan = User.objects.get(username="ivan")
    assert ivan.groups.filter(name="Модераторы").exists()
    assert ivan.has_perm("sources.moderate_source")
    client.force_login(ivan)
    assert client.get(
        reverse("sources:edit", args=[data["source"].pk])
    ).status_code == 200
    # убираем пользователя из группы, право пропадает
    ivan.groups.remove(Group.objects.get(name="Модераторы"))
    ivan = User.objects.get(username="ivan")
    assert not ivan.has_perm("sources.moderate_source")


def test_profile_edit_only_self(client, data):
    """Профиль редактируется только свой"""
    client.force_login(data["ivan"])
    client.post(reverse("users:profile_edit"), {
        "name": "Иван П.", "first_name": "Иван", "last_name": "Петров",
        "email": "ivan@example.com",
    })
    data["ivan"].refresh_from_db()
    data["anna"].refresh_from_db()
    assert data["ivan"].name == "Иван П."
    assert data["anna"].name == "Иванова Анна"


def test_password_reset_email(client, data):
    """Письмо со ссылкой восстановления пароля"""
    client.post(reverse("users:password_reset"), {
        "email": "anna@example.com",
    })
    assert len(mail.outbox) == 1
    assert "/users/reset/" in mail.outbox[0].body
    assert "anna" in mail.outbox[0].body


def test_password_change(client, data):
    """Смена пароля авторизованным пользователем"""
    client.force_login(data["anna"])
    response = client.post(reverse("users:password_change"), {
        "old_password": "Secret-pass-123",
        "new_password1": "New-secret-456",
        "new_password2": "New-secret-456",
    })
    assert response.url == reverse("users:password_change_done")
    data["anna"].refresh_from_db()
    assert data["anna"].check_password("New-secret-456")
