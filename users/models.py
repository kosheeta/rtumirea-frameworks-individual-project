from typing import TYPE_CHECKING

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse

if TYPE_CHECKING:
    from django.db.models.manager import RelatedManager

    from researches.models import Research
    from sources.models import Source


class User(AbstractUser):
    # логин, пароль, email и права наследуются от AbstractUser
    name = models.CharField(max_length=150, verbose_name="Имя")
    email = models.EmailField(unique=True, verbose_name="Email")

    REQUIRED_FIELDS = ["email", "name"]

    # обратные связи, нужны только для подсказок в ide
    if TYPE_CHECKING:
        researches: RelatedManager[Research]
        sources: RelatedManager[Source]

    def is_moderator(self) -> bool:
        return self.has_perm("sources.moderate_source")

    def get_absolute_url(self):
        return reverse("users:detail", args=[self.pk])

    def __str__(self) -> str:
        return self.name or self.username

    class Meta:
        ordering = ["name"]
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
