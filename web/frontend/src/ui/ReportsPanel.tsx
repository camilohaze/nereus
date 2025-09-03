import React, { useState } from 'react'
import { apiFetch } from '../lib/fetch'
const API = (import.meta as any).env.VITE_API_BASE || 'http://localhost:8000'

export default function ReportsPanel(){
  const [fmt,setFmt] = useState<'pdf'|'csv'>('pdf')
  const gen = async ()=>{
    const r = await apiFetch(`${API}/report/mission?fmt=${fmt}`)
    if(r.ok){
      const blob = await r.blob()
      const a = document.createElement('a')
      a.href = URL.createObjectURL(blob); a.download = `mission_report.${fmt}`; a.click()
    }
  }
  return <div style={{padding:12}}>
    <h3>Reportes</h3>
    <select value={fmt} onChange={e=>setFmt(e.target.value as any)}>
      <option value="pdf">PDF</option>
      <option value="csv">CSV</option>
    </select>
    <button onClick={gen} style={{marginLeft:8}}>Generar</button>
  </div>
}
