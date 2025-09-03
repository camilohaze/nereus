import React, { useEffect, useState } from 'react'
import { apiFetch } from '../lib/fetch'
const API = (import.meta as any).env.VITE_API_BASE || 'http://localhost:8000'

type Item = { t:string, type:string, desc:string }

export default function MissionTimeline(){
  const [items,setItems] = useState<Item[]>([])
  const [routeId,setRouteId] = useState<string>('active')
  useEffect(()=>{ (async ()=>{
    const r = await apiFetch(`${API}/replay/timeline`)
    if(r.ok){ setItems(await r.json()) }
  })() },[])
  const recalc = async ()=>{
    const r = await apiFetch(`${API}/planner/recalc?route=${routeId}`, { method:'POST' })
    if(r.ok){ alert('Recalculado') }
  }
  return <div style={{padding:12}}>
    <h3>Timeline de misión</h3>
    <div><button onClick={recalc}>Recalcular (ETA/Wh)</button></div>
    <ol>
      {items.map((it,idx)=>(<li key={idx}><strong>{it.t}</strong> — {it.type}: {it.desc}</li>))}
    </ol>
  </div>
}
