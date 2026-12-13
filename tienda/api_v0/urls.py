from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views

router = DefaultRouter()
router.register('productos', views.ProductoViewSet, basename='producto')
router.register('categorias', views.CategoriaViewSet, basename='categoria')

urlpatterns = [
    path('auth/login/', TokenObtainPairView.as_view(), name='v0_login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='v0_refresh'),
    path('auth/me/', views.me, name='v0_me'),
    path('bodega/productos/', views.bodega_productos, name='v0_bodega_productos'),
    path('bodega/stock/', views.bodega_stock, name='v0_bodega_stock'),
    path('bodega/solicitudes/', views.bodega_solicitar, name='v0_bodega_solicitar'),
    path('', include(router.urls)),
]
