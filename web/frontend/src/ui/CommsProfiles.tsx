import React, { useEffect, useState } from 'react'
import { apiFetch } from '../lib/fetch'
const API = (import.meta as any).env.VITE_API_BASE || 'http://localhost:8000'

export default function CommsProfiles(){
  const [cfg,setCfg] = useState<any>({profiles:{}})
  useEffect(()=>{ (async ()=>{
    const r = await apiFetch(`${API}/comms/profiles`); if(r.ok) setCfg(await r.json())
  })() },[])
  const save = async ()=>{
    await apiFetch(`${API}/comms/profiles`, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(cfg) })
    alert('Perfiles guardados')
  }
  return <div style={{padding:12}}>
    <h3>Comunicaciones (DTN)</h3>
    <textarea style={{width:'100%',height:220}} value={JSON.stringify(cfg,null,2)} onChange={e=>setCfg(JSON.parse(e.target.value))}/>
    <div><button onClick={save}>Guardar</button></div>
  </div>
}
