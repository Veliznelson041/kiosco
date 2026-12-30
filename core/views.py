from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from .forms import EmpleadoEditar, EmpleadoNuevo
from .models import Usuario
from .permisos import roles

class Ingreso(LoginView):
    template_name = "form.html"
    extra_context = {"titulo": "Iniciar sesión"}

    def dispatch(self, request, *args, **kwargs):
        if not Usuario.objects.exists():
            return redirect("primer_uso")
        return super().dispatch(request, *args, **kwargs)

def primer_uso(request):
    if Usuario.objects.exists():
        return redirect("login")
    form = EmpleadoNuevo(request.POST or None)
    if form.is_valid():
        user = form.save(commit=False)
        user.rol = Usuario.Rol.ADMIN
        user.is_superuser = user.is_staff = True
        user.save()
        login(request, user)
        return redirect("inicio")
    return render(request, "form.html", {"form": form, "titulo": "Crear administrador"})

@login_required
def inicio(request):
    return render(request, "inicio.html")

@roles("admin")
def empleados(request):
    return render(request, "empleados.html", {"empleados": Usuario.objects.all()})

@roles("admin")
def empleado_form(request, pk=None):
    if pk:
        form = EmpleadoEditar(request.POST or None, instance=get_object_or_404(Usuario, pk=pk))
    else:
        form = EmpleadoNuevo(request.POST or None)
    if form.is_valid():
        if form.instance.pk == request.user.pk and not form.instance.is_active:
            form.add_error("is_active", "No podés desactivar tu propio usuario.")
        else:
            form.save()
            return redirect("empleados")
    return render(request, "form.html", {"form": form, "titulo": "Empleado"})