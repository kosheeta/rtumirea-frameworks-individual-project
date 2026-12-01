from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.db.models import Count

from researches.models import Research

from .models import User


class ResearchInline(admin.TabularInline):
    model = Research
    fields = ("title", "slug")
    readonly_fields = ("slug",)
    extra = 0
    show_change_link = True


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = (
        "username", "name", "email", "researches_count", "sources_count",
        "is_staff", "is_active",
    )
    list_display_links = ("username", "name")
    search_fields = ("username", "name", "email")
    ordering = ("name",)
    list_per_page = 20
    inlines = (ResearchInline,)
    fieldsets = UserAdmin.fieldsets + (  # type: ignore[operator]
        ("Дополнительная информация", {"fields": ("name",)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Дополнительная информация", {"fields": ("name", "email")}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            researches_total=Count("researches", distinct=True),
            sources_total=Count("sources", distinct=True),
        )

    @admin.display(description="Исследований", ordering="researches_total")
    def researches_count(self, obj):
        return obj.researches_total

    @admin.display(description="Источников", ordering="sources_total")
    def sources_count(self, obj):
        return obj.sources_total
