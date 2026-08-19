from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.presentacion, name="presentacion"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("hijo/<int:hijo_id>/", views.hijo_detail, name="hijo_detail"),
    path("guias/", views.guias_list, name="guias_list"),
    path("guias/<int:guia_id>/", views.guia_detail, name="guia_detail"),
    path("beneficios/", views.beneficios_list, name="beneficios_list"),
    path("especialistas/", views.especialistas_list, name="especialistas_list"),
    path("especialistas/agregar/", views.especialista_create, name="especialista_create"),
]
