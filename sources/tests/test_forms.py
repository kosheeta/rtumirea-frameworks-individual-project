"""Формы источников: фильтр и создание/редактирование"""
import pytest
from django import forms

from conftest import THIS_YEAR
from sources.forms import SourceFilterForm, SourceForm


def form_data(research, **changes):
    data = {
        "research": research.pk,
        "author": "Петров П. П.",
        "title": "Новая книга",
        "year": THIS_YEAR - 2,
        "url": "https://example.org",
        "status": "new",
    }
    data.update(changes)
    return data


def test_valid_form(research):
    form = SourceForm(form_data(research))
    assert form.is_valid(), form.errors


def test_url_without_scheme_gets_https(research):
    form = SourceForm(form_data(research, url="example.org/book"))
    assert form.is_valid()
    assert form.cleaned_data["url"] == "https://example.org/book"


@pytest.mark.parametrize(
    "field, value",
    [
        ("year", THIS_YEAR + 1),
        ("year", 1200),
        ("year", ""),
        ("author", "123"),
        ("author", "И"),
        ("title", ""),
        ("url", "не ссылка"),
        ("status", "unknown"),
    ],
)
def test_invalid_field(research, field, value):
    form = SourceForm(form_data(research, **{field: value}))
    assert not form.is_valid()
    assert field in form.errors


def test_title_spaces_cleaned(research):
    form = SourceForm(form_data(research, title="  Новая    книга "))
    assert form.is_valid()
    assert form.cleaned_data["title"] == "Новая книга"


def test_duplicate_in_research_rejected(source, research):
    form = SourceForm(form_data(
        research, author="иванов и. и.", title="МЕТОДЫ АНАЛИЗА ДАННЫХ"
    ))
    assert not form.is_valid()
    assert "уже есть" in form.non_field_errors()[0]


def test_same_source_in_other_research_allowed(source, another_research):
    form = SourceForm(form_data(
        another_research, author=source.author, title=source.title
    ))
    assert form.is_valid()


def test_edit_not_duplicate_of_itself(source, research):
    form = SourceForm(
        form_data(research, author=source.author, title=source.title),
        instance=source,
    )
    assert form.is_valid()


def test_research_choices_limited_to_own(
    research, another_research, another_user, moderator
):
    def choices(account):
        field = SourceForm(user=account).fields["research"]
        assert isinstance(field, forms.ModelChoiceField)
        return set(field.queryset)

    assert choices(another_user) == {another_research}
    assert choices(moderator) == {research, another_research}


@pytest.mark.parametrize(
    "data, valid",
    [
        ({}, True),
        ({"year_from": 2010, "year_to": 2020}, True),
        ({"year_from": 2020, "year_to": 2010}, False),
        ({"year_to": THIS_YEAR + 1}, False),
        ({"year_from": "abc"}, False),
        ({"sort": "bad"}, False),
    ],
)
def test_filter_form(db, data, valid):
    assert SourceFilterForm(data).is_valid() is valid
