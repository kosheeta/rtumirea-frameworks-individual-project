"""Страницы источников: список, поиск, карточка, формы"""
from django.urls import reverse

from conftest import THIS_YEAR
from sources.models import Source


def test_list_title_and_pagination(client, many_sources):
    response = client.get(reverse("sources:list"))
    assert response.context["title"] == "Источники"
    assert response.context["is_paginated"]
    assert len(response.context["sources"]) == 5
    assert response.context["total"] == 7


def test_pagination_keeps_filters(client, many_sources):
    response = client.get(reverse("sources:list"), {"sort": "old"})
    assert response.context["query_string"] == "sort=old"
    assert "?sort=old&page=2" in response.content.decode()
    response = client.get(
        reverse("sources:list"), {"sort": "old", "page": 2}
    )
    assert [s.year for s in response.context["sources"]] == [2020, 2021]


def test_filters(client, source, outdated_source, excluded_source):
    url = reverse("sources:list")
    response = client.get(url, {"year_from": THIS_YEAR - 3})
    assert set(response.context["sources"]) == {source}
    response = client.get(url, {"status": "excluded"})
    assert list(response.context["sources"]) == [excluded_source]
    response = client.get(url, {"fresh": "on"})
    assert outdated_source not in response.context["sources"]


def test_bad_filter_shows_error_and_empty_list(client, source):
    response = client.get(reverse("sources:list"), {"year_from": "abc"})
    assert response.context["form"].errors
    assert response.context["total"] == 0


def test_mine_filter(user_client, source, another_research, another_user):
    Source.objects.create(
        research=another_research, user=another_user, author="Чужой А. А.",
        title="Чужая книга", year=2020,
    )
    response = user_client.get(reverse("sources:list"), {"mine": "on"})
    assert list(response.context["sources"]) == [source]


def test_search(client, source, outdated_source):
    url = reverse("sources:search")
    response = client.get(url, {"q": "МАШИННОЕ"})
    assert list(response.context["sources"]) == [outdated_source]
    response = client.get(url, {"author": "иван"})
    assert list(response.context["sources"]) == [source]
    response = client.get(url)
    assert response.context["searched"] is False


def test_detail_content(client, source):
    response = client.get(source.get_absolute_url())
    page = response.content.decode()
    assert response.context["title"] == source.title
    assert source.format_citation() in page
    assert "актуальный" in page
    # анониму кнопки изменения не показываются
    assert "Редактировать" not in page


def test_create_sets_user_and_redirects(user_client, user, research):
    response = user_client.post(reverse("sources:create"), {
        "research": research.pk, "author": "Петров П. П.",
        "title": "Новая книга", "year": 2023, "url": "", "status": "new",
    })
    source = Source.objects.get(title="Новая книга")
    assert response.url == source.get_absolute_url()
    assert source.user == user


def test_create_invalid_keeps_values(user_client, research):
    response = user_client.post(reverse("sources:create"), {
        "research": research.pk, "author": "Петров П. П.",
        "title": "Новая книга", "year": THIS_YEAR + 5, "status": "new",
    })
    assert response.status_code == 200
    assert "Новая книга" in response.content.decode()
    assert not Source.objects.filter(title="Новая книга").exists()


def test_create_initial_from_research(user_client, research):
    response = user_client.get(
        reverse("sources:create"), {"research": research.slug}
    )
    assert response.context["form"].initial["research"] == research


def test_edit(user_client, source, research):
    response = user_client.post(reverse("sources:edit", args=[source.pk]), {
        "research": research.pk, "author": source.author,
        "title": "Изменённое название", "year": source.year,
        "url": source.url, "status": "checked",
    })
    source.refresh_from_db()
    assert response.url == source.get_absolute_url()
    assert source.title == "Изменённое название"
    assert source.status == Source.Status.CHECKED


def test_exclude_and_return(user_client, source):
    url = reverse("sources:exclude", args=[source.pk])
    assert user_client.get(url).status_code == 405
    user_client.post(url)
    source.refresh_from_db()
    assert source.status == Source.Status.EXCLUDED
    user_client.post(url)
    source.refresh_from_db()
    assert source.status == Source.Status.NEW


def test_delete(user_client, source, research):
    url = reverse("sources:delete", args=[source.pk])
    assert "Удалить источник?" in user_client.get(url).content.decode()
    response = user_client.post(url)
    assert response.url == research.get_absolute_url()
    assert not Source.objects.filter(pk=source.pk).exists()
