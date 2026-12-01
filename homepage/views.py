from datetime import date

from django.db.models import Avg, Case, Count, F, Max, Min, Q, Value, When
from django.shortcuts import render
from django.views.generic import TemplateView

from researches.models import Research
from sourcehub.utils import DataMixin
from sources.models import Source
from users.models import User


class HomePageView(DataMixin, TemplateView):
    template_name = "homepage/index.html"
    title_page = "Главная"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["counts"] = {
            "users_count": User.objects.count(),
            "researches_count": Research.objects.count(),
            "sources_count": Source.objects.count(),
        }
        # только нужные поля, название исследования берём через F
        context["latest"] = (
            Source.objects.not_excluded()
            .annotate(research_title=F("research__title"))
            .values("id", "author", "title", "year", "research_title")[:3]
        )
        return context


class AboutView(DataMixin, TemplateView):
    template_name = "homepage/about.html"
    title_page = "О сервисе"


class StatisticsView(DataMixin, TemplateView):
    template_name = "homepage/statistics.html"
    title_page = "Статистика"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        year = date.today().year
        context["totals"] = Source.objects.aggregate(
            sources_count=Count("id"),
            new_count=Count("id", filter=Q(status=Source.Status.NEW)),
            checked_count=Count(
                "id", filter=Q(status=Source.Status.CHECKED)
            ),
            excluded_count=Count(
                "id", filter=Q(status=Source.Status.EXCLUDED)
            ),
            average_year=Avg("year"),
            oldest_year=Min("year"),
            newest_year=Max("year"),
        )
        context["by_research"] = Research.objects.annotate(
            sources_count=Count(
                "sources",
                filter=~Q(sources__status=Source.Status.EXCLUDED),
            ),
            average_year=Avg("sources__year"),
        ).order_by("-sources_count", "title")
        context["by_relevance"] = (
            Source.objects.not_excluded().annotate(
                relevance=Case(
                    When(year__gte=year - 3, then=Value("актуальный")),
                    When(year__gte=year - 7,
                         then=Value("требует проверки")),
                    default=Value("устаревший"),
                )
            )
            .values("relevance")
            .annotate(sources_count=Count("id"))
            .order_by("-sources_count")
        )
        context["old_researches"] = (
            Research.objects.annotate(average_year=Avg("sources__year"))
            .filter(average_year__lt=2020)
            .order_by("average_year")
        )
        return context


def page_not_found(request, exception):
    return render(request, "homepage/404.html", status=404)
