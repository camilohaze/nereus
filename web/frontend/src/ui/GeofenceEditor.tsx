import React, { useEffect, useRef, useState } from 'react'
import maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
const API = (import.meta as any).env.VITE_API_BASE || '/api'

export default function GeofenceEditor(){
  const ref = useRef<HTMLDivElement>(null)
  const [mode,setMode] = useState<'poly'|'circle'>('poly')
  const [name,setName] = useState('no-go-1')
  const [editing,setEditing] = useState(false)
  const [snap,setSnap] = useState(true)
  const [route,setRoute] = useState<number[][]|null>(null)

  useEffect(()=>{
    if(!ref.current) return
    const map = new maplibregl.Map({ container: ref.current, style: 'https://demotiles.maplibre.org/style.json', center: [-75.58,6.24], zoom: 5 })
    map.addControl(new maplibregl.NavigationControl())
    const pts: [number,number][] = []; (ref.current as any)._pts = pts
    const handles: any[] = []

    function drawHandles(){ handles.forEach(h=>h.remove()); handles.length=0;
      pts.forEach((p,i)=>{
        const h = new maplibregl.Marker({draggable:true, color:'#ff1744'}).setLngLat(p).addTo(map)
        h.on('dragend', ()=>{
          const ll = h.getLngLat(); let xy:[number,number]=[ll.lng,ll.lat]
          if(snap && route){ xy = snapToRoute(xy, route) }
          pts[i]=xy; h.setLngLat(xy)
        })
        handles.push(h)
      })
    }
    ;(ref.current as any)._drawHandles = drawHandles

    map.on('click', e=>{ if(!editing){ pts.push([e.lngLat.lng, e.lngLat.lat]); new maplibregl.Marker().setLngLat([e.lngLat.lng, e.lngLat.lat]).addTo(map) } })

    // Load route candidate(s) for snapping
    fetch(`${API}/planner/candidates?limit=1`).then(r=>r.json()).then(j=>{
      try{ setRoute(j.routes[0].geojson.geometry.coordinates || null) }catch{}
    })

    ;(ref.current as any)._getGeoJSON = ()=>{
      if(mode==='poly'){
        return { type:'Feature', geometry:{ type:'Polygon', coordinates:[pts] }, properties:{ name, type:'no-go' } }
      }else{
        if(pts.length<1) return null
        const c = pts[0]; const rkm = 1.0
        return { type:'Feature', geometry:{ type:'Point', coordinates:c }, properties:{ name, type:'no-go', circle_km:rkm } }
      }
    }

    return ()=>{ map.remove() }
  },[mode, snap, editing])

  function dist2(a:number[], b:number[]){ const dx=a[0]-b[0], dy=a[1]-b[1]; return dx*dx+dy*dy }
  function snapToRoute(p:number[], route:number[][]){
    let best = p, bestD = Infinity
    for(let i=1;i<route.length;i++){
      const a=route[i-1], b=route[i]
      const ap=[p[0]-a[0], p[1]-a[1]], ab=[b[0]-a[0], b[1]-a[1]]
      const ab2=ab[0]*ab[0]+ab[1]*ab[1] || 1e-9
      let t=(ap[0]*ab[0]+ap[1]*ab[1])/ab2; t=Math.max(0, Math.min(1,t))
      const q=[a[0]+ab[0]*t, a[1]+ab[1]*t]; const d=dist2(p,q); if(d<bestD){ bestD=d; best=q as any }
    }
    return best as [number,number]
  }

  const save = async ()=>{
    const g = (ref.current as any)._getGeoJSON?.(); if(!g) return
    await fetch(`${API}/planner/geofences`, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(g) })
    alert('Geocerca guardada')
  }

  return <div style={{display:'grid', gridTemplateColumns:'1fr 2fr', gap:8, padding:12}}>
    <div>
      <h3>Geocercas</h3>
      <div><label>Nombre: </label><input value={name} onChange={e=>setName(e.target.value)}/></div>
      <div style={{marginTop:8}}>
        <label><input type="radio" checked={mode==='poly'} onChange={()=>setMode('poly')}/> Polígono</label><br/>
        <label><input type="radio" checked={mode==='circle'} onChange={()=>setMode('circle')}/> Círculo (1 km)</label>
      </div>
      <div style={{marginTop:8}}>
        <label><input type="checkbox" checked={editing} onChange={e=>{ setEditing(e.target.checked); if(e.target.checked){ (ref.current as any)?._drawHandles?.() } }}/> Editar vértices</label>
        <label style={{marginLeft:8}}><input type="checkbox" checked={snap} onChange={e=>setSnap(e.target.checked)}/> Snap a ruta</label>
      </div>
      <button onClick={save} style={{marginTop:8}}>Guardar</button>
    </div>
    <div ref={ref} style={{height:360}}/>
  </div>
}
