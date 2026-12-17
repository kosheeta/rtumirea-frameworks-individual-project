"""Модель Source: поля, связи и методы"""
import pytest

from conftest import THIS_YEAR
from sources.models import Source


def test_source_created_with_relations(source, research, user):
    assert source.research == research
    assert source.user == user
    assert source.status == Source.Status.NEW
    assert source in research.sources.all()
    assert source in user.sources.all()


def test_str_and_citation(source):
    assert str(source) == "Иванов И. И. – Методы анализа данных"
    assert source.format_citation() == (
        f"Иванов И. И. Методы анализа данных ({THIS_YEAR - 1}). "
        "https://example.org/book"
    )


def test_absolute_url(source):
    assert source.get_absolute_url() == f"/sources/{source.pk}/"


@pytest.mark.parametrize(
    "age, relevance",
    [
        (0, "актуальный"),
        (3, "актуальный"),
        (4, "требует проверки"),
        (7, "требует проверки"),
        (8, "устаревший"),
        (30, "устаревший"),
    ],
)
def test_relevance_by_age(research, user, age, relevance):
    source = Source.objects.create(
        research=research, user=user, author="Автор А. А.",
        title="Книга", year=THIS_YEAR - age,
    )
    assert source.get_age() == age
    assert source.get_relevance() == relevance


def test_short_name_generated_by_db(source):
    # GeneratedField считается базой и обновляется после save()
    assert source.short_name == f"Иванов И. И., {THIS_YEAR - 1}"
    source.year = 2000
    source.save()
    source.refresh_from_db()
    assert source.short_name == "Иванов И. И., 2000"


def test_delete_research_deletes_sources(source, research):
    research.delete()
    assert not Source.objects.filter(pk=source.pk).exists()
