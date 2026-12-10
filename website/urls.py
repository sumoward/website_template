from django.contrib import admin
from django.urls import include, path

from . import views

urlpatterns = [
    path("", views.HomepageView.as_view(), name="home"),
    path("whitepaper/", include("psl.urls")),

    path("admin/", admin.site.urls),
]
