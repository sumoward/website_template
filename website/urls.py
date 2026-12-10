from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

from . import views

urlpatterns = [
    path("", views.HomepageView.as_view(), name="home"),
    path("whitepaper/", include("psl.urls", namespace="whitepaper")),

    path("admin/", admin.site.urls),
]

urlpatterns += [
    re_path(r'^static/(?P<path>.*)$', serve, {
        'document_root': settings.STATIC_ROOT
    }),
]
