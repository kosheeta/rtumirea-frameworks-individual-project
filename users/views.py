from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from sourcehub.utils import DataMixin

from .forms import CustomUserCreationForm, ProfileForm
from .models import User


class UserListView(DataMixin, ListView):
    template_name = "users/user_list.html"
    context_object_name = "users"
    title_page = "Пользователи"
    paginate_by = 10

    def get_queryset(self):
        return User.objects.filter(is_active=True).annotate(
            researches_count=Count("researches", distinct=True),
            sources_count=Count("sources", distinct=True),
        ).order_by("name")


class UserDetailView(DataMixin, DetailView):
    object: User
    model = User
    template_name = "users/user_detail.html"
    context_object_name = "user_obj"
    pk_url_kwarg = "user_id"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.object
        return self.get_mixin_context(
            context,
            title=user.name,
            researches=user.researches.order_by("title"),
            sources_count=user.sources.count(),
            is_own_profile=self.request.user == user,
        )


class RegisterView(DataMixin, CreateView):
    form_class = CustomUserCreationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("users:register_done")
    title_page = "Регистрация"


class RegisterDoneView(DataMixin, TemplateView):
    template_name = "registration/register_done.html"
    title_page = "Регистрация завершена"


class ProfileView(LoginRequiredMixin, UserDetailView):
    # свой профиль, id берётся из сессии, а не из адреса
    def get_object(self, queryset=None) -> User:
        return User.objects.get(pk=self.request.user.pk)


class ProfileUpdateView(LoginRequiredMixin, SuccessMessageMixin, DataMixin,
                        UpdateView):
    model = User
    form_class = ProfileForm
    template_name = "users/profile_form.html"
    success_url = reverse_lazy("users:profile")
    success_message = "Профиль сохранён"
    title_page = "Редактирование профиля"

    def get_object(self, queryset=None) -> User:
        # редактировать можно только себя
        return User.objects.get(pk=self.request.user.pk)
