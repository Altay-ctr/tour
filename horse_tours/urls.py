from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from tours.site_views import home, submit_booking

urlpatterns = [
    path("", home, name="home"),
    path("booking/", submit_booking, name="submit_booking"),
    path("admin/", admin.site.urls), path("api/", include("tours.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]
