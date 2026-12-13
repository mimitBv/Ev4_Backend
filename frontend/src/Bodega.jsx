import { useEffect, useState } from 'react'
import { api } from './api.js'

// Usa los servicios /api/v1/ de Bodega a través del backend Django de MusicPro.
export default function Bodega({ usuario }) {
  const [catalogo, setCatalogo] = useState([])
  const [sku, setSku] = useState('')
  const [stock, setStock] = useState(null)
  const [cantidad, setCantidad] = useState(1)
  const [mensaje, setMensaje] = useState({ tipo: '', texto: '' })

  const fallo = err => setMensaje({ tipo: 'error', texto: err.message })

  useEffect(() => {
    api('GET', '/bodega/productos/').then(setCatalogo).catch(fallo)
  }, [])

  async function consultar(e) {
    e.preventDefault()
    setStock(null)
    try {
      setStock(await api('GET', `/bodega/stock/?sku=${encodeURIComponent(sku)}`))
      setMensaje({})
    } catch (err) { fallo(err) }
  }

  async function solicitar() {
    try {
      const r = await api('POST', '/bodega/solicitudes/', { sku, cantidad: Number(cantidad) })
      setMensaje({ tipo: 'ok', texto: `Solicitud enviada a Bodega: ${JSON.stringify(r)}` })
    } catch (err) {
      fallo(err)
    }
  }

  return (
    <section>
      {mensaje.texto && <p className={mensaje.tipo}>{mensaje.texto}</p>}
      <form className="card" onSubmit={consultar}>
        <h2>Consultar stock en Bodega</h2>
        <input placeholder="SKU" value={sku} onChange={e => setSku(e.target.value)} required />
        <button>Consultar</button>
        {stock && (
          <div>
            <p>Stock en la sucursal: <b>{stock.stock_local}</b></p>
            <p>Respuesta de Bodega: <code>{JSON.stringify(stock.bodega)}</code></p>
            {usuario.is_staff && <>
              <input type="number" min="1" value={cantidad} onChange={e => setCantidad(e.target.value)} />
              <button type="button" onClick={solicitar}>Solicitar reposición</button>
            </>}
          </div>
        )}
      </form>

      <h2>Catálogo de Bodega</h2>
      <table>
        <thead><tr><th>SKU</th><th>Nombre</th><th>¿Existe en MusicPro?</th><th></th></tr></thead>
        <tbody>
          {catalogo.map((p, i) => (
            <tr key={p.sku || i}>
              <td>{p.sku}</td><td>{p.nombre}</td><td>{p.existe_en_musicpro ? 'Sí' : 'No'}</td>
              <td><button onClick={() => setSku(p.sku)}>Usar SKU</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
