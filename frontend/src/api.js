// Cliente de la API interna /api/v0/ de MusicPro con autenticación JWT Bearer.
const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v0'

export class ApiError extends Error {
  constructor(status, data) {
    super(mensajeError(status, data))
    this.status = status
    this.data = data
  }
}

function mensajeError(status, data) {
  switch (status) {
    case 0: return 'No fue posible conectar con el servidor Django.'
    case 400: return 'Revisa los datos ingresados.'
    case 401: return data?.code === 'token_not_valid'
      ? 'Tu sesión expiró. Vuelve a iniciar sesión.'
      : (data?.detail || 'Credenciales incorrectas.')
    case 403: return 'Acceso denegado: no tienes permisos para esta acción.'
    case 404: return 'El registro solicitado no existe.'
    case 502: return data?.detail || 'El sistema externo no respondió correctamente.'
    default: return 'Ocurrió un error en el servidor. Intenta nuevamente.'
  }
}

export const sesion = {
  get access() { return localStorage.getItem('access') },
  get refresh() { return localStorage.getItem('refresh') },
  guardar({ access, refresh }) {
    localStorage.setItem('access', access)
    if (refresh) localStorage.setItem('refresh', refresh)
  },
  cerrar() {
    localStorage.removeItem('access')
    localStorage.removeItem('refresh')
  },
}

async function enviar(metodo, ruta, cuerpo, conToken = true) {
  const headers = { 'Content-Type': 'application/json' }
  if (conToken && sesion.access) headers.Authorization = `Bearer ${sesion.access}`
  let resp
  try {
    resp = await fetch(API_URL + ruta, {
      method: metodo,
      headers,
      body: cuerpo ? JSON.stringify(cuerpo) : undefined,
    })
  } catch {
    throw new ApiError(0, null)
  }
  const data = resp.status === 204 ? null : await resp.json().catch(() => null)
  return { resp, data }
}

async function renovarToken() {
  if (!sesion.refresh) return false
  const { resp, data } = await enviar('POST', '/auth/refresh/', { refresh: sesion.refresh }, false)
  if (!resp.ok) return false
  sesion.guardar(data)
  return true
}

// Solicitud protegida: si el access token venció (401) intenta renovarlo una vez.
export async function api(metodo, ruta, cuerpo) {
  let { resp, data } = await enviar(metodo, ruta, cuerpo)
  if (resp.status === 401 && await renovarToken()) {
    ({ resp, data } = await enviar(metodo, ruta, cuerpo))
  }
  if (resp.status === 401) {
    sesion.cerrar()
    window.dispatchEvent(new Event('sesion-expirada'))
  }
  if (!resp.ok) throw new ApiError(resp.status, data)
  return data
}

export async function login(username, password) {
  const { resp, data } = await enviar('POST', '/auth/login/', { username, password }, false)
  if (!resp.ok) throw new ApiError(resp.status, data)
  sesion.guardar(data)
}
