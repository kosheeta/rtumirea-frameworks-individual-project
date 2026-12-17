"""Разграничение доступа к исследованиям и источникам"""
import pytest
from django.urls import reverse

from researches.models import Research
from sources.models import Source

pytestmark = pytest.mark.access


@pytest.mark.parametrize(
    "name, needs_object",
    [
        ("sources:create", False),
        ("researches:create", False),
        ("sources:edit", True),
        ("sources:delete", True),
    ],
)
def test_anonymous_redirected_to_login(client, source, name, needs_object):
    url = reverse(name, args=[source.pk] if needs_object else [])
    response = client.get(url)
    assert response.status_code == 302
    assert response.url.startswith(reverse("users:login"))


def test_anonymous_cannot_exclude(client, source):
    response = client.post(reverse("sources:exclude", args=[source.pk]))
    assert response.status_code == 302
    source.refresh_from_db()
    assert source.status == Source.Status.NEW


@pytest.mark.parametrize(
    "name, method",
    [
        ("sources:edit", "get"),
        ("sources:edit", "post"),
        ("sources:delete", "post"),
        ("sources:exclude", "post"),
    ],
)
def test_another_user_gets_403(another_client, source, name, method):
    url = reverse(name, args=[source.pk])
    response = getattr(another_client, method)(url, {"title": "Взлом"})
    assert response.status_code == 403
    source.refresh_from_db()
    assert source.title == "Методы анализа данных"
    assert source.status == Source.Status.NEW


def test_another_user_cannot_edit_research(another_client, research):
    url = reverse("researches:edit", args=[research.slug])
    assert another_client.get(url).status_code == 403
    another_client.post(url, {"title": "Взлом исследования", "slug": "x"})
    research.refresh_from_db()
    assert research.title == "Анализ данных"


def test_cannot_add_source_to_foreign_research(another_client, research):
    response = another_client.post(reverse("sources:create"), {
        "research": research.pk, "author": "Чужой А. А.",
        "title": "Подброшенная книга", "year": 2020, "status": "new",
    })
    assert "research" in response.context["form"].errors
    assert not Source.objects.filter(title="Подброшенная книга").exists()


def test_owner_cannot_be_forged(another_client, another_user, user):
    # поле user в форме игнорируется, владелец берётся из сессии
    another_client.post(reverse("researches:create"), {
        "title": "Моё исследование", "slug": "", "user": user.pk,
    })
    assert Research.objects.get(title="Моё исследование").user == (
        another_user
    )


def test_source_author_in_foreign_research_can_edit(
    another_client, another_user, research
):
    # тот, кто добавил источник, может его править
    source = Source.objects.create(
        research=research, user=another_user, author="Петров П. П.",
        title="Своя книга", year=2020,
    )
    url = reverse("sources:edit", args=[source.pk])
    assert another_client.get(url).status_code == 200


def test_moderator_can_edit_and_exclude(moderator_client, source):
    url = reverse("sources:edit", args=[source.pk])
    assert moderator_client.get(url).status_code == 200
    moderator_client.post(reverse("sources:exclude", args=[source.pk]))
    source.refresh_from_db()
    assert source.status == Source.Status.EXCLUDED


def test_edit_buttons_only_for_owner(user_client, another_client, source):
    url = source.get_absolute_url()
    assert "Редактировать" in user_client.get(url).content.decode()
    assert "Редактировать" not in another_client.get(url).content.decode()


def test_403_page_is_own(another_client, source):
    response = another_client.get(reverse("sources:edit", args=[source.pk]))
    assert "только её владелец" in response.content.decode()
