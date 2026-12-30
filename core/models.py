from django.db import models

# Create your models here.

from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    class Rol(models.TextChoices):
        ADMIN = "admin", "Administrador"
        CAJERO = "cajero", "Cajero"
        STOCK = "stock", "Stock y compras"

    rol = models.CharField(max_length=10, choices=Rol.choices, default=Rol.CAJERO)

class Arranque(models.Model):
    fecha = models.DateTimeField(auto_now_add=True)