"""Формы регистрации, входа и профиля"""
from conftest import PASSWORD
from users.forms import CustomUserCreationForm, LoginForm, ProfileForm


def register_data(**changes):
    data = {
        "username": "masha",
        "name": "Соколова Мария",
        "email": "Masha@Example.com",
        "password1": "Very-strong-123",
        "password2": "Very-strong-123",
    }
    data.update(changes)
    return data


def test_registration_form_valid(db):
    form = CustomUserCreationForm(register_data())
    assert form.is_valid(), form.errors
    user = form.save()
    assert user.email == "masha@example.com"
    assert user.check_password("Very-strong-123")


def test_registration_passwords_mismatch(db):
    form = CustomUserCreationForm(register_data(password2="Other-123456"))
    assert "password2" in form.errors


def test_registration_duplicates(user):
    form = CustomUserCreationForm(register_data(email="ANNA@example.com"))
    assert "email" in form.errors
    form = CustomUserCreationForm(register_data(username="ANNA"))
    assert "username" in form.errors


def test_login_form(user):
    form = LoginForm(data={"username": "anna", "password": PASSWORD})
    assert form.is_valid()
    assert form.get_user() == user
    form = LoginForm(data={"username": "anna", "password": "wrong"})
    assert not form.is_valid()


def test_login_hint_for_user_without_password(db):
    from users.models import User

    old = User.objects.create(username="old", name="Старый",
                              email="old@example.com")
    old.set_unusable_password()
    old.save()
    form = LoginForm(data={"username": "old", "password": "anything"})
    assert not form.is_valid()
    assert "Забыли пароль" in form.non_field_errors()[0]


def test_profile_email_taken(user, another_user):
    form = ProfileForm(
        {"name": "Иван", "email": "anna@example.com"},
        instance=another_user,
    )
    assert "email" in form.errors
    form = ProfileForm(
        {"name": "Иван", "email": "ivan@example.com"},
        instance=another_user,
    )
    assert form.is_valid()
