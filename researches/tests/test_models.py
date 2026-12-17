"""Модель Research: slug, адрес, права"""
import pytest

from researches.models import Research


def test_str_and_owner(research, user):
    assert str(research) == "Анализ данных"
    assert research.belongs_to(user)
    assert research in user.researches.all()


def test_slug_from_title(research):
    assert research.slug == "analiz-dannyh"
    assert research.get_absolute_url() == "/researches/analiz-dannyh/"


def test_slug_is_unique(research, another_user):
    second = Research.objects.create(user=another_user, title="Анализ данных")
    assert second.slug == "analiz-dannyh-2"


def test_reserved_slug_not_used(user):
    # раньше исследование «Create» получало адрес страницы создания
    research = Research.objects.create(user=user, title="Create")
    assert research.slug == "create-2"


def test_manual_slug_kept(user):
    research = Research.objects.create(
        user=user, title="Нейросети", slug="neural"
    )
    assert research.slug == "neural"


@pytest.mark.parametrize(
    "who, allowed",
    [("user", True), ("another_user", False), ("moderator", True)],
)
def test_can_edit(research, request, who, allowed):
    account = request.getfixturevalue(who)
    assert research.can_edit(account) is allowed


def test_anonymous_cannot_edit(research):
    from django.contrib.auth.models import AnonymousUser

    assert research.can_edit(AnonymousUser()) is False
