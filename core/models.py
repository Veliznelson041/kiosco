from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q

def dinero(**kw):
    return models.DecimalField(max_digits=12, decimal_places=2, **kw)

def cantidad_field(**kw):
    return models.DecimalField(max_digits=12, decimal_places=3, **kw)

def fk(modelo, **kw):
    return models.ForeignKey(modelo, on_delete=models.PROTECT, **kw)

class Medio(models.TextChoices):
    EFECTIVO = "efectivo", "Efectivo"
    TARJETA = "tarjeta", "Tarjeta"
    TRANSFERENCIA = "transferencia", "Transferencia"
    CUENTA = "cuenta", "Cuenta corriente"

# Empleados
class Usuario(AbstractUser):
    class Rol(models.TextChoices):
        ADMIN = "admin", "Administrador"
        CAJERO = "cajero", "Cajero"
        STOCK = "stock", "Stock y compras"

    rol = models.CharField(max_length=10, choices=Rol.choices, default=Rol.CAJERO)

# Personas
class Persona(models.Model):
    nombre = models.CharField(max_length=100)
    identificacion = models.CharField(max_length=20, blank=True)
    telefono = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    direccion = models.CharField(max_length=150, blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        abstract = True

    def __str__(self):
        return self.nombre

class Cliente(Persona):
    cuenta_habilitada = models.BooleanField(default=False)

class Proveedor(Persona):
    condicion_pago = models.CharField(max_length=100, blank=True)

# Productos y stock
class Categoria(models.Model):
    nombre = models.CharField(max_length=60, unique=True)

    def __str__(self):
        return self.nombre

class Producto(models.Model):
    codigo = models.CharField(max_length=50)
    nombre = models.CharField(max_length=120)
    categoria = fk(Categoria, null=True, blank=True)
    proveedor = fk(Proveedor, null=True, blank=True)
    por_peso = models.BooleanField(default=False)
    precio_compra = dinero(default=0)
    precio_venta = dinero()
    stock = cantidad_field(default=0)
    stock_minimo = cantidad_field(default=0)
    activo = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["codigo"], condition=Q(activo=True), name="codigo_unico_activo"),
            models.CheckConstraint(condition=Q(stock__gte=0), name="stock_no_negativo"),
            models.CheckConstraint(condition=Q(precio_venta__gte=0, precio_compra__gte=0), name="precios_no_negativos"),
        ]

    def __str__(self):
        return self.nombre

class MovimientoStock(models.Model):
    class Tipo(models.TextChoices):
        VENTA = "venta"
        COMPRA = "compra"
        AJUSTE = "ajuste"
        DEVOLUCION = "devolucion"
        ANULACION = "anulacion"

    producto = fk(Producto)
    tipo = models.CharField(max_length=12, choices=Tipo.choices)
    cantidad = cantidad_field()  # negativa si sale
    motivo = models.CharField(max_length=200, blank=True)
    usuario = fk(settings.AUTH_USER_MODEL)
    fecha = models.DateTimeField(auto_now_add=True)

# Cajas
class Caja(models.Model):
    nombre = models.CharField(max_length=40, unique=True)
    activa = models.BooleanField(default=True)

class TurnoCaja(models.Model):
    caja = fk(Caja)
    usuario = fk(settings.AUTH_USER_MODEL)
    apertura = models.DateTimeField(auto_now_add=True)
    monto_inicial = dinero()
    cierre = models.DateTimeField(null=True, blank=True)
    monto_contado = dinero(null=True, blank=True)
    observacion = models.CharField(max_length=200, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["caja"], condition=Q(cierre__isnull=True), name="un_turno_abierto_por_caja"),
        ]

# Ventas
class Venta(models.Model):
    turno = fk(TurnoCaja)
    usuario = fk(settings.AUTH_USER_MODEL)
    cliente = fk(Cliente, null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    total = dinero(default=0)
    anulada = models.BooleanField(default=False)
    motivo_anulacion = models.CharField(max_length=200, blank=True)

class DetalleVenta(models.Model):
    venta = fk(Venta, related_name="detalles")
    producto = fk(Producto)
    cantidad = cantidad_field()
    precio_unitario = dinero()

class Pago(models.Model):
    venta = fk(Venta, related_name="pagos")
    medio = models.CharField(max_length=15, choices=Medio.choices)
    importe = dinero()

# Compras
class Compra(models.Model):
    proveedor = fk(Proveedor)
    comprobante = models.CharField(max_length=40, blank=True)
    medio = models.CharField(max_length=15, choices=Medio.choices)
    usuario = fk(settings.AUTH_USER_MODEL)
    fecha = models.DateTimeField(auto_now_add=True)
    total = dinero(default=0)
    anulada = models.BooleanField(default=False)
    motivo_anulacion = models.CharField(max_length=200, blank=True)

class DetalleCompra(models.Model):
    compra = fk(Compra, related_name="detalles")
    producto = fk(Producto)
    cantidad = cantidad_field()
    costo_unitario = dinero()

# Gastos e ingresos
class GastoIngreso(models.Model):
    class Tipo(models.TextChoices):
        GASTO = "gasto"
        INGRESO = "ingreso"

    tipo = models.CharField(max_length=10, choices=Tipo.choices)
    categoria = models.CharField(max_length=60)
    descripcion = models.CharField(max_length=200)
    importe = dinero()
    medio = models.CharField(max_length=15, choices=Medio.choices)
    turno = fk(TurnoCaja, null=True, blank=True)
    usuario = fk(settings.AUTH_USER_MODEL)
    fecha = models.DateTimeField(auto_now_add=True)

# Cuentas corrientes
class MovimientoCuenta(models.Model):
    cliente = fk(Cliente, null=True, blank=True)
    proveedor = fk(Proveedor, null=True, blank=True)
    importe = dinero()  # positivo suma deuda, negativo la paga
    medio = models.CharField(max_length=15, choices=Medio.choices, blank=True)
    turno = fk(TurnoCaja, null=True, blank=True)
    detalle = models.CharField(max_length=200)
    usuario = fk(settings.AUTH_USER_MODEL)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(cliente__isnull=False, proveedor__isnull=True)
                | Q(cliente__isnull=True, proveedor__isnull=False),
                name="cliente_o_proveedor",
            ),
        ]