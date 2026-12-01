from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from researches.models import Research
from sourcehub.utils import DataMixin, OwnerRequiredMixin

from .forms import SourceFilterForm, SourceForm
from .models import Source

SORT_FIELDS = {
    "new": ("-year", "title"),
    "old": ("year", "title"),
    "author": ("author", "title"),
    "research": ("research__title", "-year"),
}


class SourceListView(DataMixin, ListView):
    model = Source
    template_name = "sources/source_list.html"
    context_object_name = "sources"
    title_page = "Источники"
    extra_context = {"page_description": "Фильтр, сортировка и поиск"}

    def get_queryset(self):
        self.form = SourceFilterForm(self.request.GET or None)
        sources = Source.objects.with_related()
        sort = "new"
        if self.form.is_valid():
            data = self.form.cleaned_data
            if data["research"]:
                sources = sources.filter(research=data["research"])
            if data["user"]:
                sources = sources.filter(user=data["user"])
            if data["status"]:
                sources = sources.filter(status=data["status"])
            if data["year_from"]:
                sources = sources.filter(year__gte=data["year_from"])
            if data["year_to"]:
                sources = sources.filter(year__lte=data["year_to"])
            if data["fresh"]:
                sources = sources.fresh()
            if data["mine"] and self.request.user.is_authenticated:
                sources = sources.filter(research__user=self.request.user)
            sort = data["sort"] or "new"
        elif self.form.is_bound:
            # при ошибках в форме показываем пустой список, а не всё подряд
            sources = sources.none()
        return sources.order_by(*SORT_FIELDS[sort])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context, form=self.form, total=context["paginator"].count
        )


class SourceSearchView(DataMixin, ListView):
    template_name = "sources/source_search.html"
    context_object_name = "sources"
    title_page = "Поиск источников"
    paginate_by = None

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()
        author_start = self.request.GET.get("author", "").strip()
        sources = Source.objects.none()
        if query:
            sources = Source.objects.filter(
                Q(title__icontains=query) | Q(author__icontains=query)
            )
        if author_start:
            found = Source.objects.filter(author__istartswith=author_start)
            sources = sources & found if query else found
        return sources.with_related()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "").strip()
        author = self.request.GET.get("author", "").strip()
        return self.get_mixin_context(
            context, query=query, author=author,
            searched=bool(query or author),
        )


class SourceDetailView(DataMixin, DetailView):
    object: Source
    model = Source
    template_name = "sources/source_detail.html"
    context_object_name = "source"
    pk_url_kwarg = "source_id"

    def get_queryset(self):
        return Source.objects.with_related()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context, title=self.object.title,
            can_edit=self.object.can_edit(self.request.user),
        )


class FormUserMixin:
    # передаём пользователя в форму, чтобы ограничить список исследований
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()  # type: ignore[misc]
        kwargs["user"] = self.request.user  # type: ignore[attr-defined]
        return kwargs


class SourceCreateView(LoginRequiredMixin, SuccessMessageMixin, FormUserMixin,
                       DataMixin, CreateView):
    model = Source
    form_class = SourceForm
    template_name = "sources/source_form.html"
    title_page = "Новый источник"
    success_message = "Источник «%(title)s» добавлен"

    def get_initial(self):
        # если пришли со страницы исследования, подставляем его
        initial = super().get_initial()
        slug = self.request.GET.get("research")
        research = Research.objects.filter(slug=slug).first()
        if research:
            initial["research"] = research
        return initial

    def get_form_kwargs(self):
        # тот, кто добавил источник, берётся из сессии
        kwargs = super().get_form_kwargs()
        kwargs["instance"] = Source(user=self.request.user)
        return kwargs


class SourceUpdateView(OwnerRequiredMixin, SuccessMessageMixin, FormUserMixin,
                       DataMixin, UpdateView):
    model = Source
    form_class = SourceForm
    template_name = "sources/source_form.html"
    context_object_name = "source"
    pk_url_kwarg = "source_id"
    title_page = "Редактирование источника"
    success_message = "Изменения сохранены"


class SourceDeleteView(OwnerRequiredMixin, SuccessMessageMixin, DataMixin,
                       DeleteView):
    object: Source
    model = Source
    template_name = "sources/source_confirm_delete.html"
    context_object_name = "source"
    pk_url_kwarg = "source_id"
    title_page = "Удаление источника"
    success_message = "Источник удалён"

    def get_success_url(self):
        return self.object.research.get_absolute_url()


@login_required
@require_POST
def source_exclude(request, source_id):
    source = get_object_or_404(Source, pk=source_id)
    if not source.can_edit(request.user):
        raise PermissionDenied
    if source.status == Source.Status.EXCLUDED:
        source.status = Source.Status.NEW
        messages.info(request, "Источник возвращён в исследование")
    else:
        source.status = Source.Status.EXCLUDED
        messages.warning(request, "Источник исключён из исследования")
    source.save(update_fields=["status"])
    return redirect(source.get_absolute_url())
