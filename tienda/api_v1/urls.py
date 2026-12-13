from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views

urlpatterns = [
    # JWT para el sistema externo (Bodega)
    path('auth/login/', TokenObtainPairView.as_view(), name='v1_login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='v1_refresh'),

    # Servicios publicados (rol Proveedor)
    path('productos/stock-critico/', views.stock_critico, name='v1_stock_critico'),
    path('productos/disponibilidad/', views.disponibilidad, name='v1_disponibilidad'),
    path('avisos-despacho/', views.avisos_despacho, name='v1_avisos_despacho'),
]
