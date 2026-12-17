from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


def add_bootstrap(form):
    for field in form.fields.values():
        field.widget.attrs["class"] = "form-control"


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap(self)
        self.fields["username"].label = "Логин"

    def clean(self):
        # у импортированных пользователей пароля нет, authenticate()
        # для них всегда неудачен, поэтому подсказываем отдельно
        username = self.cleaned_data.get("username")
        user = User.objects.filter(username=username).first()
        if user is not None and not user.has_usable_password():
            raise forms.ValidationError(
                "Для этой учётной записи нужно задать пароль "
                "через «Забыли пароль?»"
            )
        return super().clean()


class CustomUserCreationForm(UserCreationForm):
    username = forms.CharField(label="Логин")
    name = forms.CharField(label="Имя для отображения", max_length=150)
    email = forms.EmailField(label="Электронная почта")

    class Meta:
        model = User
        fields = ("username", "name", "email")

    field_order = ["username", "name", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap(self)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Пользователь с таким email уже есть"
            )
        return email


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("name", "first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap(self)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        taken = User.objects.filter(email__iexact=email).exclude(
            pk=self.instance.pk
        )
        if taken.exists():
            raise forms.ValidationError(
                "Этот email уже занят другим пользователем"
            )
        return email
