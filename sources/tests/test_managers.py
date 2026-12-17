"""Методы SourceQuerySet"""
from conftest import THIS_YEAR
from sources.models import Source


def test_with_related_loads_in_one_query(
    source, outdated_source, django_assert_num_queries
):
    with django_assert_num_queries(1):
        titles = [
            (item.research.title, item.user.name)
            for item in Source.objects.with_related()
        ]
    assert len(titles) == 2


def test_not_excluded(source, excluded_source):
    assert list(Source.objects.not_excluded()) == [source]


def test_fresh_and_outdated(source, outdated_source, excluded_source):
    assert set(Source.objects.fresh()) == {source, excluded_source}
    assert list(Source.objects.outdated()) == [outdated_source]


def test_methods_can_be_combined(source, outdated_source, excluded_source):
    assert list(Source.objects.fresh().not_excluded()) == [source]


def test_with_age(source, outdated_source):
    ages = dict(Source.objects.with_age().values_list("title", "age"))
    assert ages["Методы анализа данных"] == 1
    assert ages["Машинное обучение"] == 10


def test_empty_result(db):
    assert not Source.objects.fresh().exists()
    assert Source.objects.fresh().count() == 0
    assert THIS_YEAR > 2000
