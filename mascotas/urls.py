from django.urls import path

from . import views

app_name = "mascotas"

urlpatterns = [
    path("", views.ListaMascotasView.as_view(), name="lista"),
    path("nueva/", views.CrearMascotaView.as_view(), name="crear"),
    path("<int:pk>/editar/", views.EditarMascotaView.as_view(), name="editar"),
    path("<int:pk>/eliminar/", views.EliminarMascotaView.as_view(), name="eliminar"),
]
