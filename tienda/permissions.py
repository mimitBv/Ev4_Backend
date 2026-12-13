from rest_framework.permissions import SAFE_METHODS, BasePermission

GRUPO_BODEGA = 'sistema_bodega'


class EsStaffOSoloLectura(BasePermission):
    """API interna /api/v0/: cualquier usuario autenticado puede consultar,
    solo el personal (is_staff) puede crear, modificar o eliminar."""
    message = 'Solo el personal de MusicPro puede modificar productos.'

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)


class EsSistemaBodega(BasePermission):
    """API externa /api/v1/: solo usuarios del grupo 'sistema_bodega'
    (la cuenta de integración del compañero) pueden usar estos servicios."""
    message = 'Este servicio solo está disponible para el sistema Bodega.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.groups.filter(name=GRUPO_BODEGA).exists())
