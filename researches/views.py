from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Avg, Count, Max, Min
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from sourcehub.utils import DataMixin, OwnerRequiredMixin
from sources.models import Source
from users.models import User

from .forms import ResearchForm
from .models import Research

SORT_FIELDS = {
    "title": ("title",),
    "user": ("user__name", "title"),
    "count": ("-sources_count", "title"),
}


class ResearchListView(DataMixin, ListView):
    model = Research
    template_name = "researches/research_list.html"
    context_object_name = "researches"
    title_page = "Исследования"
    paginate_by = 6

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()
        user_id = self.request.GET.get("user", "").strip()
        sort = self.request.GET.get("sort", "title")
        researches = Research.objects.select_related("user").annotate(
            sources_count=Count("sources")
        )
        if query:
            researches = researches.filter(title__icontains=query)
        if user_id.isdigit():
            researches = researches.filter(user_id=int(user_id))
        return researches.order_by(
            *SORT_FIELDS.get(sort, SORT_FIELDS["title"])
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            users=User.objects.all(),
            query=self.request.GET.get("q", ""),
            selected_user=self.request.GET.get("user", ""),
            sort=self.request.GET.get("sort", "title"),
        )


class ResearchDetailView(DataMixin, DetailView):
    object: Research
    model = Research
    template_name = "researches/research_detail.html"
    context_object_name = "research"

    def get_queryset(self):
        return Research.objects.select_related("user")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sources = Source.objects.filter(research=self.object).not_excluded()
        sources = sources.select_related("user")
        stats = sources.aggregate(
            count=Count("id"),
            average_year=Avg("year"),
            oldest_year=Min("year"),
            newest_year=Max("year"),
        )
        relevances = [source.get_relevance() for source in sources]
        stats["actual_count"] = relevances.count("актуальный")
        stats["outdated_count"] = relevances.count("устаревший")
        return self.get_mixin_context(
            context, title=self.object.title, sources=sources, stats=stats,
            can_edit=self.object.can_edit(self.request.user),
        )


class ResearchCreateView(LoginRequiredMixin, SuccessMessageMixin, DataMixin,
                         CreateView):
    model = Research
    form_class = ResearchForm
    template_name = "researches/research_form.html"
    title_page = "Новое исследование"
    success_message = "Исследование создано"

    def get_form_kwargs(self):
        # владелец берётся из сессии, а не из формы
        kwargs = super().get_form_kwargs()
        kwargs["instance"] = Research(user=self.request.user)
        return kwargs


class ResearchUpdateView(OwnerRequiredMixin, SuccessMessageMixin, DataMixin,
                         UpdateView):
    model = Research
    form_class = ResearchForm
    template_name = "researches/research_form.html"
    context_object_name = "research"
    title_page = "Редактирование исследования"
    success_message = "Изменения сохранены"
