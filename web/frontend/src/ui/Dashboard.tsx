import React from 'react'
import { useQuery } from '@tanstack/react-query'
const API = import.meta.env.VITE_API_BASE || 'http://localhost:8000'
export default function Dashboard(){
  const { data } = useQuery({ queryKey:['telem'], queryFn: async()=>{
    const r = await fetch(`${API}/telem/summary`); return r.ok ? r.json() : {}
  }, refetchInterval: 1000 })
  return <div style={{padding:12, fontFamily:'sans-serif'}}>
    <h3>Estado</h3>
    <div>SoC: {Math.round((data?.soc||0)*100)}%</div>
    <div>Balance Wh/h: {Math.round(data?.energy_balance_wh_h||0)}</div>
    <div>Links: {data?.links_up||0}</div>
    <div>Alertas: {(data?.alerts||[]).join(', ')}</div>
  </div>
}
