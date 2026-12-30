from django.contrib.auth.views import LogoutView
from django.urls import path
from core import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("ingresar/", views.Ingreso.as_view(), name="login"),
    path("salir/", LogoutView.as_view(), name="logout"),
    path("primer-uso/", views.primer_uso, name="primer_uso"),
    path("empleados/", views.empleados, name="empleados"),
    path("empleados/nuevo/", views.empleado_form, name="empleado_nuevo"),
    path("empleados/<int:pk>/", views.empleado_form, name="empleado_editar"),
]