import { useEffect, useState } from 'react'
import './App.css'

const modules = ['Overview', 'Controllers', 'Devices', 'Clients', 'Wireless', 'Monitoring', 'Settings']

async function api(path, options = {}) {
  const token = localStorage.getItem('wifi_token')
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) }
  if (token) headers.Authorization = `Bearer ${token}`
  const response = await fetch(path, { ...options, headers })
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(body.detail || `Request failed (${response.status})`)
  }
  if (response.status === 204) return null
  return response.json()
}

function Login({ onLogin }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const submit = async (event) => {
    event.preventDefault()
    setError('')
    try {
      const result = await api('/api/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) })
      localStorage.setItem('wifi_token', result.access_token)
      onLogin()
    } catch (err) {
      setError(err.message)
    }
  }
  return (
    <main className="min-h-screen grid place-items-center bg-slate-950 p-6">
      <form onSubmit={submit} className="w-full max-w-sm rounded-2xl border border-slate-800 bg-slate-900 p-7 shadow-2xl">
        <h1 className="text-2xl font-semibold text-white">Central WiFi</h1>
        <p className="mt-1 text-sm text-slate-400">Sign in to manage your network</p>
        {error && <div className="mt-4 rounded-lg bg-red-950 px-3 py-2 text-sm text-red-300">{error}</div>}
        <label className="mt-6 block text-sm text-slate-300">Email<input required type="email" value={email} onChange={e => setEmail(e.target.value)} className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white" /></label>
        <label className="mt-4 block text-sm text-slate-300">Password<input required type="password" value={password} onChange={e => setPassword(e.target.value)} className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white" /></label>
        <button className="mt-6 w-full rounded-lg bg-cyan-500 px-4 py-2 font-semibold text-slate-950">Sign in</button>
      </form>
    </main>
  )
}

function StatusCard({ label, value, tone = 'cyan' }) {
  const tones = { cyan: 'text-cyan-400', green: 'text-emerald-400', red: 'text-red-400', amber: 'text-amber-400' }
  return <div className="rounded-xl border border-slate-800 bg-slate-900 p-5"><div className="text-sm text-slate-400">{label}</div><div className={`mt-2 text-3xl font-semibold ${tones[tone]}`}>{value}</div></div>
}

function DataTable({ columns, rows, empty = 'No records found.' }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-slate-800">
      {rows.length === 0 ? <div className="p-6 text-sm text-slate-400">{empty}</div> :
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-900 text-slate-400"><tr>{columns.map(column => <th key={column.key} className="px-4 py-3">{column.label}</th>)}</tr></thead>
          <tbody>{rows.map((row, index) => <tr key={row.id || index} className="border-t border-slate-800">{columns.map(column => <td key={column.key} className="px-4 py-3 text-slate-300">{String(row[column.key] ?? '—')}</td>)}</tr>)}</tbody>
        </table>}
    </div>
  )
}

function Panel({ title, loading, error, children, action }) {
  return <section><div className="mb-5 flex items-center justify-between"><h2 className="text-xl font-semibold text-white">{title}</h2>{action}</div>{loading ? <div className="rounded-xl border border-slate-800 p-6 text-slate-400">Loading…</div> : error ? <div className="rounded-xl border border-red-900 bg-red-950 p-6 text-red-300">{error}</div> : children}</section>
}

function ModuleView({ module }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [controllers, setControllers] = useState([])
  const [sites, setSites] = useState([])
  const [inventory, setInventory] = useState([])
  const [selectedController, setSelectedController] = useState('')
  const [selectedSite, setSelectedSite] = useState('')

  useEffect(() => {
    let active = true
    setLoading(true); setError('')
    const path = module === 'Overview' || module === 'Monitoring' ? '/api/monitoring/overview' :
      module === 'Controllers' ? '/api/controllers' : null
    if (!path) { setLoading(false); setData(null); return () => { active = false } }
    api(path).then(value => active && setData(value)).catch(err => active && setError(err.message)).finally(() => active && setLoading(false))
    return () => { active = false }
  }, [module])

  useEffect(() => {
    if (module !== 'Devices' && module !== 'Clients') return
    api('/api/controllers').then(setControllers).catch(err => setError(err.message))
  }, [module])

  useEffect(() => {
    if (!selectedController) { setSites([]); setSelectedSite(''); return }
    api(`/api/controllers/${selectedController}/sites`).then(setSites).catch(err => setError(err.message))
  }, [selectedController])

  useEffect(() => {
    if (!selectedController || !selectedSite) { setInventory([]); return }
    setLoading(true); setError('')
    const path = module === 'Devices'
      ? `/api/controllers/${selectedController}/sites/${selectedSite}/devices`
      : `/api/controllers/${selectedController}/sites/${selectedSite}/clients`
    api(path).then(setInventory).catch(err => setError(err.message)).finally(() => setLoading(false))
  }, [module, selectedController, selectedSite])

  if (module === 'Overview' || module === 'Monitoring') {
    return <Panel title={module === 'Overview' ? 'Network overview' : 'Monitoring'} loading={loading} error={error}>
      {data && <>
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <StatusCard label="Controllers" value={data.controller_count} />
          <StatusCard label="Devices" value={data.total_devices} />
          <StatusCard label="Online" value={data.online_devices} tone="green" />
          <StatusCard label="Connected clients" value={data.connected_clients} tone="amber" />
        </div>
        <div className="mt-6"><DataTable columns={[{ key:'controller_id',label:'Controller'},{key:'site_name',label:'Site'},{key:'total_devices',label:'Devices'},{key:'online_devices',label:'Online'},{key:'connected_clients',label:'Clients'}]} rows={data.sites || []} empty="No live site data available." /></div>
      </>}
    </Panel>
  }
  if (module === 'Controllers') {
    return <Panel title="Controllers" loading={loading} error={error}><DataTable columns={[{key:'name',label:'Name'},{key:'vendor',label:'Vendor'},{key:'address',label:'Address'},{key:'status',label:'Status'}]} rows={data || []} empty="No controllers registered." /></Panel>
  }
  if (module === 'Devices' || module === 'Clients') {
    const columns = module === 'Devices'
      ? [{ key:'name', label:'Name' }, { key:'model', label:'Model' }, { key:'ip_address', label:'IP address' }, { key:'status', label:'Status' }, { key:'mac_address', label:'MAC address' }]
      : [{ key:'name', label:'Name' }, { key:'ip_address', label:'IP address' }, { key:'ssid', label:'SSID' }, { key:'status', label:'Status' }, { key:'mac_address', label:'MAC address' }]
    return <Panel title={module} loading={loading} error={error}>
      <div className="mb-4 flex flex-wrap gap-3">
        <select value={selectedController} onChange={e => setSelectedController(e.target.value)} className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white"><option value="">Select controller</option>{controllers.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select>
        <select value={selectedSite} onChange={e => setSelectedSite(e.target.value)} className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white"><option value="">Select site</option>{sites.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select>
      </div>
      <DataTable columns={columns} rows={inventory} empty={`No ${module.toLowerCase()} returned for the selected site.`} />
    </Panel>
  }
  if (module === 'Wireless') return <Panel title="Wireless" loading={false} error=""><div className="rounded-xl border border-slate-800 p-6 text-slate-400">Wireless controls are shown only for controllers with verified wireless capabilities.</div></Panel>
  return <Panel title="Settings" loading={false} error=""><div className="grid gap-4 md:grid-cols-2"><div className="rounded-xl border border-slate-800 p-5"><h3 className="font-semibold text-white">Organizations</h3><p className="mt-2 text-sm text-slate-400">Managed through the organization and user APIs.</p></div><div className="rounded-xl border border-slate-800 p-5"><h3 className="font-semibold text-white">Users and roles</h3><p className="mt-2 text-sm text-slate-400">Platform admin, organization admin, operator, and read-only roles are enforced by the backend.</p></div></div></Panel>
}

export default function App() {
  const [authenticated, setAuthenticated] = useState(Boolean(localStorage.getItem('wifi_token')))
  const [module, setModule] = useState('Overview')
  if (!authenticated) return <Login onLogin={() => setAuthenticated(true)} />
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 md:flex">
      <aside className="border-b border-slate-800 bg-slate-900 px-4 py-4 md:w-64 md:border-b-0 md:border-r md:p-5">
        <div className="text-lg font-semibold text-white">Central WiFi</div>
        <nav className="mt-4 flex gap-2 overflow-x-auto md:flex-col">{modules.map(item => <button key={item} onClick={() => setModule(item)} className={`rounded-lg px-3 py-2 text-left text-sm ${module === item ? 'bg-cyan-500 text-slate-950' : 'text-slate-300 hover:bg-slate-800'}`}>{item}</button>)}</nav>
        <button onClick={() => { localStorage.removeItem('wifi_token'); setAuthenticated(false) }} className="mt-4 rounded-lg px-3 py-2 text-sm text-slate-400 hover:text-white md:mt-8">Sign out</button>
      </aside>
      <main className="min-w-0 flex-1 p-5 md:p-8"><ModuleView module={module} /></main>
    </div>
  )
}
