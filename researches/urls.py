from django.urls import path

from . import views

app_name = "researches"

urlpatterns = [
    path("", views.ResearchListView.as_view(), name="list"),
    path("create/", views.ResearchCreateView.as_view(), name="create"),
    path("<slug:slug>/", views.ResearchDetailView.as_view(), name="detail"),
    path("<slug:slug>/edit/", views.ResearchUpdateView.as_view(),
         name="edit"),
]
