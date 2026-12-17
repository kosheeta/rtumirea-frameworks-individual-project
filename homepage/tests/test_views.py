"""Главная и статистика"""
from django.urls import reverse

from sources.models import Source


def test_homepage_counts_and_latest(client, source, outdated_source,
                                    excluded_source):
    response = client.get(reverse("homepage:index"))
    assert response.context["title"] == "Главная"
    assert response.context["counts"]["sources_count"] == 3
    titles = [item["title"] for item in response.context["latest"]]
    # исключённый источник на главной не показывается
    assert "Статистика" not in titles
    assert "Методы анализа данных" in response.content.decode()


def test_homepage_empty(client, db):
    response = client.get(reverse("homepage:index"))
    assert "Источников пока нет" in response.content.decode()


def test_statistics_totals(client, source, outdated_source, excluded_source):
    Source.objects.filter(pk=source.pk).update(status=Source.Status.CHECKED)
    totals = client.get(reverse("homepage:statistics")).context["totals"]
    assert totals["sources_count"] == 3
    assert totals["checked_count"] == 1
    assert totals["new_count"] == 1
    assert totals["excluded_count"] == 1


def test_statistics_groups(client, research, source, outdated_source,
                           excluded_source):
    context = client.get(reverse("homepage:statistics")).context
    row = context["by_research"].get(pk=research.pk)
    # исключённый не считается
    assert row.sources_count == 2
    relevance = {
        item["relevance"]: item["sources_count"]
        for item in context["by_relevance"]
    }
    assert relevance == {"актуальный": 1, "устаревший": 1}


def test_about_page(client, db):
    response = client.get(reverse("homepage:about"))
    assert response.context["title"] == "О сервисе"
    assert "требует проверки" in response.content.decode()


def test_navigation_for_anonymous_and_user(client, user_client, db):
    assert "Войти" in client.get("/").content.decode()
    page = user_client.get("/").content.decode()
    assert "Иванова Анна" in page
    assert "Выйти" in page
