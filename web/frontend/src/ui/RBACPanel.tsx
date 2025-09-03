import React, { useEffect, useState } from 'react'
import { apiFetch } from '../lib/fetch'
const API = (import.meta as any).env.VITE_API_BASE || 'http://localhost:8000'

export default function RBACPanel(){
  const [users,setUsers] = useState<any[]>([])
  const [roles,setRoles] = useState<any[]>([])
  const [email,setEmail] = useState('')
  const [role,setRole] = useState('viewer')

  useEffect(()=>{ (async ()=>{
    const u = await apiFetch(`${API}/auth/users`); if(u.ok) setUsers(await u.json())
    const r = await apiFetch(`${API}/auth/roles`); if(r.ok) setRoles(await r.json())
  })() },[])

  const create = async ()=>{
    const r = await apiFetch(`${API}/auth/users`, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({email, role}) })
    if(r.ok){ setEmail(''); alert('Usuario creado'); const u = await apiFetch(`${API}/auth/users`); setUsers(await u.json()) }
  }

  return <div style={{padding:12}}>
    <h3>Usuarios y roles</h3>
    <div>
      <input placeholder="email" value={email} onChange={e=>setEmail(e.target.value)}/>
      <select value={role} onChange={e=>setRole(e.target.value)}>
        {roles.map((r:any)=>(<option key={r.name} value={r.name}>{r.name}</option>))}
      </select>
      <button onClick={create}>Crear</button>
    </div>
    <ul>{users.map((u:any)=>(<li key={u.id}>{u.email} — {u.role}</li>))}</ul>
  </div>
}
