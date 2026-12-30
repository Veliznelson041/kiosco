from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Usuario

class EmpleadoNuevo(UserCreationForm):
    class Meta:
        model = Usuario
        fields = ("username", "first_name", "last_name", "rol")

class EmpleadoEditar(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ("first_name", "last_name", "rol", "is_active")