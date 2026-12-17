from datetime import date

import pytest
from django.core.management import call_command
from django.test import Client

from researches.models import Research
from sources.models import Source
from users.models import User

PASSWORD = "Test-pass-12345"
THIS_YEAR = date.today().year


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="anna", name="Иванова Анна", email="anna@example.com",
        password=PASSWORD,
    )


@pytest.fixture
def another_user(db):
    return User.objects.create_user(
        username="ivan", name="Петров Иван", email="ivan@example.com",
        password=PASSWORD,
    )


@pytest.fixture
def moderator(db):
    moderator = User.objects.create_user(
        username="moder", name="Модератор", email="moder@example.com",
        password=PASSWORD,
    )
    call_command("create_moderators", "moder", stdout=None)
    return moderator


@pytest.fixture
def research(user):
    return Research.objects.create(
        user=user, title="Анализ данных", description="Курсовая работа"
    )


@pytest.fixture
def another_research(another_user):
    return Research.objects.create(
        user=another_user, title="Веб-фреймворки на Python"
    )


@pytest.fixture
def source(research, user):
    # актуальный источник: прошлый год
    return Source.objects.create(
        research=research, user=user, author="Иванов И. И.",
        title="Методы анализа данных", year=THIS_YEAR - 1,
        url="https://example.org/book",
    )


@pytest.fixture
def outdated_source(research, user):
    return Source.objects.create(
        research=research, user=user, author="Смирнов А. А.",
        title="Машинное обучение", year=THIS_YEAR - 10,
    )


@pytest.fixture
def excluded_source(research, user):
    return Source.objects.create(
        research=research, user=user, author="Кузнецов В. В.",
        title="Статистика", year=THIS_YEAR - 5,
        status=Source.Status.EXCLUDED,
    )


@pytest.fixture
def many_sources(research, user):
    # семь источников, чтобы проверить разбивку на страницы по 5
    return [
        Source.objects.create(
            research=research, user=user, author=f"Автор {number}",
            title=f"Книга {number}", year=2015 + number,
        )
        for number in range(7)
    ]


def make_client(account):
    client = Client()
    client.force_login(account)
    return client


@pytest.fixture
def user_client(user):
    return make_client(user)


@pytest.fixture
def another_client(another_user):
    return make_client(another_user)


@pytest.fixture
def moderator_client(moderator):
    return make_client(moderator)
