import { apiFetch } from '../lib/fetch'
import React, { useState } from 'react'
const API = import.meta.env.VITE_API_BASE || 'http://localhost:8000'
export default function Controls(){
  const [w,setW] = useState({time_cost:1,energy_cost:1,risk_cost:1,wave_cost:1})
  const pushWeights = async ()=>{
    await apiFetch(`${API}/control/planner/weights`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(w)})
  }
  const testManeuver = async ()=>{
    await apiFetch(`${API}/control/test-maneuver`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({yaw_rate:5,seconds:3,speed:0.5})})
  }
  return <div style={{padding:12}}>
    <h3>Control</h3><div style={{marginBottom:8}}>Presets: <button onClick={()=>setW({time_cost:1.2,energy_cost:1.8,risk_cost:1.4,wave_cost:1.2})}>Ahorro</button><button onClick={()=>setW({time_cost:1.8,energy_cost:1.0,risk_cost:1.2,wave_cost:1.0})} style={{marginLeft:6}}>Rápido</button><button onClick={()=>setW({time_cost:1.0,energy_cost:1.2,risk_cost:1.8,wave_cost:1.5})} style={{marginLeft:6}}>Seguro</button></div>
    {Object.keys(w).map((k)=>(
      <div key={k}>
        <label>{k}: </label>
        <input type="range" min={0.5} max={2.0} step={0.1} value={(w as any)[k]}
          onChange={e=>setW(prev=>({...prev,[k]:parseFloat(e.target.value)}))}/>
        <span> {(w as any)[k]}</span>
      </div>
    ))}
    <button onClick={pushWeights}>Aplicar pesos</button>
    <button onClick={testManeuver} style={{marginLeft:8}}>Test Maneuver</button>
  </div>
}
