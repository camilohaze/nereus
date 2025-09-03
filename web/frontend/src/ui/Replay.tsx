import React, { useEffect, useState } from 'react'
const API = import.meta.env.VITE_API_BASE || 'http://localhost:8000'
export default function Replay(){
  const [events,setEvents] = useState<any[]>([])
  const refresh = async ()=>{
    const r = await fetch(`${API}/replay/timeline`)
    const j = await r.json(); setEvents(j.events||[])
  }
  useEffect(()=>{ refresh(); const t=setInterval(refresh, 2000); return ()=>clearInterval(t) },[])
  return <div style={{padding:12,overflow:'auto'}}>
    <h3>Replay interactivo</h3>
    <div style={{fontFamily:'monospace', fontSize:12}}>
      {events.slice(-200).map((e,i)=>(<div key={i}>{JSON.stringify(e)}</div>))}
    </div>
  </div>
}
