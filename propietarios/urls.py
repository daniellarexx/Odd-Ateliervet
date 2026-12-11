from django.urls import path

from . import views

app_name = "propietarios"

urlpatterns = [
    path("", views.ListaPropietariosView.as_view(), name="lista"),
    path("nuevo/", views.CrearPropietarioView.as_view(), name="crear"),
    path("<int:pk>/editar/", views.EditarPropietarioView.as_view(), name="editar"),
    path("<int:pk>/eliminar/", views.EliminarPropietarioView.as_view(), name="eliminar"),
]
