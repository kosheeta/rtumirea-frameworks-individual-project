from django.urls import path

from . import views

app_name = "homepage"

urlpatterns = [
    path("", views.HomePageView.as_view(), name="index"),
    path("about/", views.AboutView.as_view(), name="about"),
    path("statistics/", views.StatisticsView.as_view(), name="statistics"),
]
