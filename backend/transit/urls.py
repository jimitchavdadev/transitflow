from django.urls import path
from transit import views

urlpatterns = [
    path("health", views.health),
    path("routes/compare", views.route_comparison),
    path("telemetry", views.telemetry_view),
    path("disruptions", views.disruptions_view),
    path("disruptions/<int:pk>/resolve", views.resolve_disruption),
]
