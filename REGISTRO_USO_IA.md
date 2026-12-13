# Registro de uso de Inteligencia Artificial — E4 API RESTful

Herramienta utilizada: **Claude (Anthropic)**, como apoyo para implementar la API RESTful, la seguridad JWT y el frontend React. El detalle también está en la hoja "Registro uso IA" de `documentacion_api.xlsx`.

| N.º | Consulta / tarea | Recomendación obtenida | Decisión y justificación |
|---|---|---|---|
| 1 | Configurar DRF con JWT | `djangorestframework-simplejwt`, `JWTAuthentication` e `IsAuthenticated` por defecto | Adoptada: toda la API queda protegida por defecto |
| 2 | Separar API interna y externa | `/api/v0/` para React y `/api/v1/` para el compañero, en `tienda/api_v0` y `tienda/api_v1` | Adoptada: cumple la separación del enunciado |
| 3 | Seguridad del token | Access de 30 min, refresh de 1 día, encabezado `Bearer` | Adoptada: token corto reduce el riesgo si se filtra |
| 4 | Permisos API interna | Lectura para autenticados, escritura solo `is_staff` (403) | Adoptada: control de acceso por rol |
| 5 | Permisos API externa | Grupo `sistema_bodega` (migración 0007) y permiso `EsSistemaBodega` | Adoptada: solo la cuenta de Bodega usa `/api/v1/` |
| 6 | Credenciales del sistema externo | Variables de entorno, nunca en el código | Adoptada: no se suben claves a GitHub |
| 7 | Actualizar inventario en avisos de despacho | `transaction.atomic` y `F('cantidad') + n` | Adoptada: evita perder cantidades con avisos simultáneos |
| 8 | Errores del sistema externo | Renovar token una vez ante 401; responder 502 si Bodega devuelve 401/403 o no responde | Adoptada: separa errores de Bodega de la sesión de React |
| 9 | Errores en React | Centralizar `fetch` en `api.js` con mensajes para 400/401/403/404/500 y cierre de sesión si el refresh falla | Adoptada: no se expone información técnica |
| 10 | Validaciones | Precio > 0, SKU vacío como NULL, cantidad >= 1, SKU y sucursal existentes | Adoptada: respuestas 400 con el campo a corregir |
| 11 | Pruebas | curl para cada endpoint y navegador automatizado para React, con Bodega simulado | Adoptada: evidencias en la hoja "Evidencias de pruebas" |

## Revisión crítica

- Se revisó que cada recomendación cumpliera el enunciado y la escala; no se agregaron funcionalidades fuera de lo pedido.
- Pendiente personal antes de la defensa: probar con el sistema real del compañero y poder explicar cada archivo (`serializers.py`, `permissions.py`, `api_v0/`, `api_v1/`, `frontend/src/api.js`).
