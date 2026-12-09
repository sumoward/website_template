from django.contrib import admin
from django.urls import include, path

from .views import HomepageView

urlpatterns = [
    path("", HomepageView.as_view(), name="home"),
    path("whitepaper/", include("psl.urls")),
    path("admin/", admin.site.urls),
]
