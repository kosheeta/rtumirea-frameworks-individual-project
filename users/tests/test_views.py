"""Регистрация, вход, выход, профиль, пароль"""
from django.core import mail
from django.urls import reverse

from conftest import PASSWORD
from users.models import User


def test_register_flow(client, db):
    response = client.post(reverse("users:register"), {
        "username": "masha", "name": "Соколова Мария",
        "email": "masha@example.com",
        "password1": "Very-strong-123", "password2": "Very-strong-123",
    })
    assert response.url == reverse("users:register_done")
    assert User.objects.filter(username="masha").exists()
    page = client.get(response.url).content.decode()
    assert "Учётная запись создана" in page


def test_register_errors_keep_form(client, user):
    response = client.post(reverse("users:register"), {
        "username": "anna", "name": "Анна", "email": "x@example.com",
        "password1": "Very-strong-123", "password2": "Very-strong-123",
    })
    assert response.status_code == 200
    assert "username" in response.context["form"].errors


def test_login_logout(client, user):
    response = client.post(reverse("users:login"), {
        "username": "anna", "password": PASSWORD,
    })
    assert response.url == reverse("homepage:index")
    assert client.get(reverse("users:profile")).status_code == 200
    # выход только через post
    assert client.get(reverse("users:logout")).status_code == 405
    client.post(reverse("users:logout"))
    assert client.get(reverse("users:profile")).status_code == 302


def test_login_wrong_password(client, user):
    response = client.post(reverse("users:login"), {
        "username": "anna", "password": "wrong",
    })
    assert response.status_code == 200
    assert not response.wsgi_request.user.is_authenticated


def test_profile_shows_own_data(user_client, user):
    response = user_client.get(reverse("users:profile"))
    assert response.context["user_obj"] == user
    assert "anna@example.com" in response.content.decode()


def test_public_profile_hides_email(client, user):
    page = client.get(user.get_absolute_url()).content.decode()
    assert "anna@example.com" not in page


def test_profile_edit(user_client, user):
    response = user_client.post(reverse("users:profile_edit"), {
        "name": "Анна И.", "first_name": "Анна", "last_name": "Иванова",
        "email": "anna@example.com",
    })
    assert response.url == reverse("users:profile")
    user.refresh_from_db()
    assert user.name == "Анна И."


def test_password_change(user_client, user):
    response = user_client.post(reverse("users:password_change"), {
        "old_password": PASSWORD,
        "new_password1": "New-secret-456",
        "new_password2": "New-secret-456",
    })
    assert response.url == reverse("users:password_change_done")
    user.refresh_from_db()
    assert user.check_password("New-secret-456")


def test_password_reset_full_flow(client, user):
    client.post(reverse("users:password_reset"),
                {"email": "anna@example.com"})
    assert len(mail.outbox) == 1
    letter = mail.outbox[0]
    assert "Восстановление пароля" in letter.subject
    link = next(
        line for line in letter.body.splitlines() if "/users/reset/" in line
    )
    path = link.split("testserver")[1]
    # первая ссылка перенаправляет на адрес с set-password
    response = client.get(path, follow=True)
    form_url = response.redirect_chain[-1][0]
    client.post(form_url, {
        "new_password1": "Reset-pass-789", "new_password2": "Reset-pass-789",
    })
    user.refresh_from_db()
    assert user.check_password("Reset-pass-789")


def test_password_reset_unknown_email(client, db):
    response = client.post(reverse("users:password_reset"),
                           {"email": "nobody@example.com"})
    assert response.url == reverse("users:password_reset_done")
    assert len(mail.outbox) == 0
