import { useEffect, useState } from 'react'
import { api } from './api.js'

const VACIO = { sku: '', nombre: '', marca: '', descripcion: '', precio: '', categoria: '' }

export default function Productos({ usuario }) {
  const [productos, setProductos] = useState([])
  const [categorias, setCategorias] = useState([])
  const [detalle, setDetalle] = useState(null)
  const [form, setForm] = useState(VACIO)
  const [editando, setEditando] = useState(null)
  const [errores, setErrores] = useState({})
  const [mensaje, setMensaje] = useState({ tipo: '', texto: '' })

  const ok = texto => setMensaje({ tipo: 'ok', texto })
  const fallo = err => {
    setMensaje({ tipo: 'error', texto: err.message })
    if (err.status === 400) setErrores(err.data || {})
  }

  async function cargar() {
    try {
      setProductos(await api('GET', '/productos/'))
    } catch (err) { fallo(err) }
  }

  useEffect(() => {
    cargar()
    api('GET', '/categorias/').then(setCategorias).catch(fallo)
  }, [])

  async function ver(id) {
    try {
      setDetalle(await api('GET', `/productos/${id}/`))
    } catch (err) { fallo(err) }
  }

  function editar(p) {
    setEditando(p.id_producto)
    setForm({ ...VACIO, ...p, sku: p.sku || '', marca: p.marca || '' })
    setErrores({})
  }

  function cancelar() {
    setEditando(null)
    setForm(VACIO)
    setErrores({})
  }

  async function guardar(e) {
    e.preventDefault()
    setErrores({})
    const datos = { ...form, precio: Number(form.precio), categoria: Number(form.categoria) || null }
    try {
      if (editando) {
        await api('PUT', `/productos/${editando}/`, datos)
        ok('Producto actualizado.')
      } else {
        const nuevo = await api('POST', '/productos/', datos)
        ok(`Producto creado con ID ${nuevo.id_producto}.`)
      }
      cancelar()
      cargar()
    } catch (err) { fallo(err) }
  }

  async function eliminar(p) {
    if (!window.confirm(`¿Eliminar "${p.nombre}"?`)) return
    try {
      await api('DELETE', `/productos/${p.id_producto}/`)
      ok('Producto eliminado.')
      if (detalle?.id_producto === p.id_producto) setDetalle(null)
      cargar()
    } catch (err) { fallo(err) }
  }

  const campo = (nombre, etiqueta, tipo = 'text') => (
    <label>
      {etiqueta}
      <input type={tipo} value={form[nombre]} onChange={e => setForm({ ...form, [nombre]: e.target.value })} />
      {errores[nombre] && <small className="error">{errores[nombre].join(' ')}</small>}
    </label>
  )

  return (
    <section>
      {mensaje.texto && <p className={mensaje.tipo}>{mensaje.texto}</p>}

      {usuario.is_staff && (
        <form className="card" onSubmit={guardar}>
          <h2>{editando ? `Editar producto #${editando}` : 'Nuevo producto'}</h2>
          {campo('sku', 'SKU')}
          {campo('nombre', 'Nombre')}
          {campo('marca', 'Marca')}
          {campo('descripcion', 'Descripción')}
          {campo('precio', 'Precio', 'number')}
          <label>
            Categoría
            <select value={form.categoria} onChange={e => setForm({ ...form, categoria: e.target.value })}>
              <option value="">Seleccione…</option>
              {categorias.map(c => <option key={c.id_categoria} value={c.id_categoria}>{c.nombre}</option>)}
            </select>
            {errores.categoria && <small className="error">{errores.categoria.join(' ')}</small>}
          </label>
          <button>{editando ? 'Guardar cambios' : 'Crear producto'}</button>
          {editando && <button type="button" onClick={cancelar}>Cancelar</button>}
        </form>
      )}

      {detalle && (
        <div className="card">
          <h2>Detalle #{detalle.id_producto}</h2>
          <p><b>{detalle.nombre}</b> ({detalle.sku || 'sin SKU'}) - {detalle.marca}</p>
          <p>{detalle.descripcion}</p>
          <p>Precio: ${detalle.precio.toLocaleString('es-CL')} · Categoría: {detalle.categoria_nombre}</p>
          <button onClick={() => setDetalle(null)}>Cerrar</button>
        </div>
      )}

      <table>
        <thead>
          <tr><th>ID</th><th>SKU</th><th>Nombre</th><th>Marca</th><th>Precio</th><th>Categoría</th><th></th></tr>
        </thead>
        <tbody>
          {productos.map(p => (
            <tr key={p.id_producto}>
              <td>{p.id_producto}</td><td>{p.sku}</td><td>{p.nombre}</td><td>{p.marca}</td>
              <td>${p.precio.toLocaleString('es-CL')}</td><td>{p.categoria_nombre}</td>
              <td>
                <button onClick={() => ver(p.id_producto)}>Ver</button>
                {usuario.is_staff && <>
                  <button onClick={() => editar(p)}>Editar</button>
                  <button onClick={() => eliminar(p)}>Eliminar</button>
                </>}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
