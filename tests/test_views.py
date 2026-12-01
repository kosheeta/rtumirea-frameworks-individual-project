"""Тесты классовых представлений и примеси DataMixin"""
import pytest
from django.urls import reverse

from researches.models import Research
from sources.models import Source
from users.models import User


@pytest.fixture
def data(db):
    user = User.objects.create_user(
        username="anna", name="Иванова Анна", email="anna@example.com"
    )
    research = Research.objects.create(user=user, title="Анализ данных")
    for number in range(7):
        Source.objects.create(
            research=research, user=user, author=f"Автор {number}",
            title=f"Книга {number}", year=2015 + number,
        )
    return {"user": user, "research": research}


def test_title_from_mixin(client, data):
    """Заголовок страницы приходит из DataMixin"""
    response = client.get(reverse("sources:list"))
    assert response.context["title"] == "Источники"
    assert "<title>Источники –" in response.content.decode()


def test_list_pagination_keeps_filters(client, data):
    """ListView делит список на страницы и сохраняет параметры"""
    response = client.get(reverse("sources:list"), {"sort": "old"})
    assert response.context["is_paginated"]
    assert len(response.context["sources"]) == 5
    assert response.context["query_string"] == "sort=old"
    response = client.get(
        reverse("sources:list"), {"sort": "old", "page": 2}
    )
    assert len(response.context["sources"]) == 2
    assert response.context["sources"][0].year == 2020


def test_detail_view_title_and_404(client, data):
    """DetailView показывает объект, для чужого id — 404"""
    source = Source.objects.get(title="Книга 0")
    response = client.get(source.get_absolute_url())
    assert response.context["title"] == source.title
    assert client.get(
        reverse("sources:detail", args=[999])
    ).status_code == 404


def test_create_view_initial(client, data):
    """CreateView подставляет исследование из параметра"""
    client.force_login(data["user"])
    response = client.get(
        reverse("sources:create"), {"research": data["research"].slug}
    )
    assert response.context["form"].initial["research"] == data["research"]


def test_template_views(client, db):
    """Статичная страница и главная работают через TemplateView"""
    assert client.get(reverse("homepage:about")).status_code == 200
    response = client.get(reverse("homepage:index"))
    assert response.context["counts"]["sources_count"] == 0
