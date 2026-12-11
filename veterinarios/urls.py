from django.urls import path

from . import views

app_name = "veterinarios"

urlpatterns = [
    path("", views.ListaVeterinariosView.as_view(), name="lista"),
    path("nuevo/", views.CrearVeterinarioView.as_view(), name="crear"),
    path("<int:pk>/editar/", views.EditarVeterinarioView.as_view(), name="editar"),
    path("<int:pk>/eliminar/", views.EliminarVeterinarioView.as_view(), name="eliminar"),
]
