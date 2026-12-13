import { useEffect, useState } from 'react'
import { api, login, sesion } from './api.js'
import Productos from './Productos.jsx'
import Bodega from './Bodega.jsx'

function Login({ onLogin }) {
  const [form, setForm] = useState({ username: '', password: '' })
  const [error, setError] = useState('')

  async function enviar(e) {
    e.preventDefault()
    setError('')
    try {
      await login(form.username, form.password)
      onLogin()
    } catch (err) {
      setError(err.status === 401 ? 'Usuario o contraseña incorrectos.' : err.message)
    }
  }

  return (
    <form className="card login" onSubmit={enviar}>
      <h2>Iniciar sesión</h2>
      <input placeholder="Usuario" value={form.username}
        onChange={e => setForm({ ...form, username: e.target.value })} required />
      <input placeholder="Contraseña" type="password" value={form.password}
        onChange={e => setForm({ ...form, password: e.target.value })} required />
      <button>Ingresar</button>
      {error && <p className="error">{error}</p>}
    </form>
  )
}

export default function App() {
  const [usuario, setUsuario] = useState(null)
  const [aviso, setAviso] = useState('')
  const [vista, setVista] = useState('productos')

  async function cargarUsuario() {
    if (!sesion.access) return
    try {
      setUsuario(await api('GET', '/auth/me/'))
      setAviso('')
    } catch {
      setUsuario(null)
    }
  }

  function salir() {
    sesion.cerrar()
    setUsuario(null)
  }

  useEffect(() => {
    cargarUsuario()
    const expirada = () => {
      setUsuario(null)
      setAviso('Tu sesión expiró. Vuelve a iniciar sesión.')
    }
    window.addEventListener('sesion-expirada', expirada)
    return () => window.removeEventListener('sesion-expirada', expirada)
  }, [])

  return (
    <main>
      <header>
        <h1>MusicPro</h1>
        {usuario && (
          <nav>
            <button className={vista === 'productos' ? 'activo' : ''} onClick={() => setVista('productos')}>Productos</button>
            <button className={vista === 'bodega' ? 'activo' : ''} onClick={() => setVista('bodega')}>Reposición Bodega</button>
            <span>{usuario.username}{usuario.is_staff ? ' (personal)' : ''}</span>
            <button onClick={salir}>Cerrar sesión</button>
          </nav>
        )}
      </header>
      {aviso && <p className="error">{aviso}</p>}
      {!usuario && <Login onLogin={cargarUsuario} />}
      {usuario && vista === 'productos' && <Productos usuario={usuario} />}
      {usuario && vista === 'bodega' && <Bodega usuario={usuario} />}
    </main>
  )
}
