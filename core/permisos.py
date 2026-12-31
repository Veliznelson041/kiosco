from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

def roles(*permitidos):
    def decorador(vista):
        @wraps(vista)
        @login_required
        def envuelta(request, *args, **kwargs):
            if request.user.is_superuser or request.user.rol in permitidos:
                return vista(request, *args, **kwargs)
            raise PermissionDenied
        return envuelta
    return decorador