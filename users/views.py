from django.db.models import Count
from django.views.generic import DetailView, ListView

from sourcehub.utils import DataMixin

from .models import User


class UserListView(DataMixin, ListView):
    template_name = "users/user_list.html"
    context_object_name = "users"
    title_page = "Пользователи"
    paginate_by = 10

    def get_queryset(self):
        return User.objects.annotate(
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
        )
